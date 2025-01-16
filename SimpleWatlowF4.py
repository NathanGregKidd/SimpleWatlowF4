import pymodbus.client as ModbusClient
from pymodbus import (
    FramerType,
    ModbusException,
    pymodbus_apply_logging_config,
)
import atexit
from time import sleep


class SimpleWatlowF4():
    def __init__(self, com_port):
        print("WATLOW")
        
        #Open the modbus port
        self.com_port = com_port
        self.framer = FramerType.RTU
        # client: ModbusClient.ModbusBaseSyncClient
        self.client = ModbusClient.ModbusSerialClient(
            self.com_port,
            framer=self.framer,
            timeout=10,
            retries=3,
            baudrate=9600,
            bytesize=8,
            parity="N",
            stopbits=1,
            handle_local_echo=True,
        )
        
        self.ensure_connection()
        atexit.register(self.cleanup)
        print("WATLOW INIT")

    def close_connection(self):
        print("...closing connection to Watlow F4 at", self.com_port)
        self.client.close()
    
    def cleanup(self):
        self.close_connection()


    def ensure_connection(self):
        if self.client.is_socket_open():
            self.client.close()
        max_tries = 3
        for i in range(max_tries):
            rr = self.client.connect()
            if rr == True:
                return rr
            else:
                sleep(1)
                continue

        return False

    def get_temp(self):
        '''
        reads the analog input 1 register of the watlow F4
        '''
        self.ensure_connection()
        rr = self.client.read_holding_registers(100)
        value_int16 = self.client.convert_from_registers(rr.registers, data_type=self.client.DATATYPE.INT16)
        temp = value_int16/10
        return temp
    
    def get_setpoint(self):
        self.ensure_connection()
        rr = self.client.read_holding_registers(300)
        value_int16 = self.client.convert_from_registers(rr.registers, data_type=self.client.DATATYPE.INT16)
        val = value_int16/10
        return val

    def set_setpoint(self, setpoint: float):
        '''
        Allowed one decimal point. Examples of acceptable setpoints:
            100.5, 100, 100.0, 4, 0, 0.0
        '''
        self.ensure_connection()
        setpoint_data = int(10 * round(setpoint, 1)) & 0xFFFF
        print("argument=",setpoint,"setpoint_data=", hex(setpoint_data))
        rr = self.client.write_registers(300, [setpoint_data])
        # print(rr.bits)
        # print(rr)
        return rr
    
    def __enter__(self):
        return self
    def __exit__(self, type, value, traceback):
        self.close_connection()
        del self




if __name__ == "__main__":
    def test_class():
        import time
        import random
        com_port = "COM8"

        while True:
            sp = random.randint(10, 20)
            with SimpleWatlowF4(com_port) as watlow:
                watlow.set_setpoint(sp)
                res = watlow.get_setpoint()

            print("setpoint:", sp, ", read setpoint:", res)
            time.sleep(3)
        
        for i in range(100):
            temp = random.uniform(-50, 50)
            print("loop #", i, ". Trying to set watlow to:", temp)
            watlow.set_setpoint(temp)

            for i in range(5):
                time.sleep(5)
                watlow.get_temp()


    def test_class_gui():
        import tkinter as tk
        root = tk.Tk("800x400")
        watlow = SimpleWatlowF4("COM8")

        temp_var = tk.StringVar()
        entry_var = tk.StringVar()
        entry = tk.Entry(root, textvariable=entry_var).grid()  

        def update_temperature():
            temp = watlow.get_temp()
            temp_var.set(temp)
            root.after(100, update_temperature)
        def button_cb():
            watlow.set_setpoint(int(entry_var.get()))



        label = tk.Label(root, text="Enter a temperature").grid()
        button = tk.Button(root, text="Send Temperature to Watlow", command=button_cb).grid()
        
        
        temp_label = tk.Label(root, textvariable=temp_var).grid()
        
        update_temperature()
        root.mainloop()

if __name__ == "__main__":
    test_class()
    test_class_gui()