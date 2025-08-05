import tkinter as tk
import serial
import threading
import sys

# Initial COM ports
COM1 = 'COM1'
COM2 = 'COM2'
COM3 = 'COM7'
COM4 = 'COM8'

# Parity options
parity_options = {
    "None": serial.PARITY_NONE,
    "Even": serial.PARITY_EVEN,
    "Odd": serial.PARITY_ODD,
    "Mark": serial.PARITY_MARK,
    "Space": serial.PARITY_SPACE
}

# Set up the serial connections (default parity)
ser1 = serial.Serial(COM1, baudrate=9600, timeout=1, parity=serial.PARITY_NONE)
ser2 = serial.Serial(COM2, baudrate=9600, timeout=1, parity=serial.PARITY_NONE)

group_number = 10

ESC_SYM = '~' #7D
CODE_WAS_FLAG = '^' #5e
CODE_WAS_ESC_SYM = ']' #5d
FLAG = f"${chr(ord('a') + group_number)}"  # Flag: '$' + 'a' + group number

def apply_de_byte_stuffering(frame): # frame:   0 + 'port_num'  + data + fcs
    i = 2
    while i < len(frame) - 1:
        if frame[i] == ESC_SYM:
            if frame[i + 1] == CODE_WAS_FLAG:
                frame = frame[0:i] + FLAG + frame[i + 2:]
                i += 2
            elif frame[i + 1] == CODE_WAS_ESC_SYM:
                frame = frame[0:i] + ESC_SYM + frame[i + 2:]
                i += 1
        else:
            i += 1
    # returns the extracted data
    return frame[2:len(frame) - 1]

class Frame:
    def __init__(self, package, port_num):
        self.flag = FLAG
        self.destination_address = '0'
        self.source_address = str(port_num)
        self.padding = (group_number - len(package)) * '#'
        self.data = package + self.padding
        self.fcs = '0'
        self.frame = self.flag + self.destination_address + self.source_address + self.data + self.fcs

    def apply_byte_stuffering(self):
        start_index = 2
        # find all esc_sym and replace them with esc_sym and code_was_esc_sym
        while True:
            flag_beginning = self.frame.find(ESC_SYM, start_index)
            if (flag_beginning == -1):
                break
            self.frame = self.frame[:flag_beginning] + ESC_SYM + CODE_WAS_ESC_SYM + self.frame[flag_beginning + 1:]
            start_index = flag_beginning + 2

         # find all FLAG and replace them with esc_sym and code_was_flag
        start_index = 2
        while True:
            flag_beginning = self.frame.find(self.flag, start_index)
            if (flag_beginning == -1):
                break
            self.frame = self.frame[:flag_beginning] + ESC_SYM + CODE_WAS_FLAG + self.frame[flag_beginning + 2:]
            start_index = flag_beginning + 2

    def get_frame_str(self):
        return self.frame



class SerialApp:
    def __init__(self, master):
        self.send_port_number = 1
        self.master = master
        self.master.title("Serial Communication App")

        # Input section
        self.input_label = tk.Label(master, text=f"Input (Send from {COM1})")
        self.input_label.pack(pady=5)
        self.input_field = tk.Entry(master)
        self.input_field.pack(pady=5)
        self.input_field.bind('<Return>', self.send_data)

        self.sent_data_label = tk.Label(master, text="Sent Data: ")
        self.sent_data_label.pack(pady=5)

        # Output section
        self.output_label = tk.Label(master, text=f"Output (Receive on {COM2})")
        self.output_label.pack(pady=5)
        self.output_field = tk.Text(master, height=20, width=60)
        self.output_field.pack(pady=5)
        self.output_field.tag_config("normal_text", foreground="black")
        self.output_field.tag_config("red_text", foreground="red")

        # Parity selection
        self.parity_var = tk.StringVar(value="None")
        self.parity_label = tk.Label(master, text="Select Parity:")
        self.parity_label.pack(pady=5)
        self.parity_menu = tk.OptionMenu(master, self.parity_var, *parity_options.keys(), command=self.set_parity)
        self.parity_menu.pack(pady=5)

        # Port speed and bytes transferred display
        self.status_label = tk.Label(master, text="", wraplength=300)
        self.status_label.pack(pady=10)

        # Button to switch COM ports
        self.switch_button = tk.Button(master, text="Switch COM Ports", command=self.switch_ports)
        self.switch_button.pack(pady=10)

        # Initialize the status label
        self.update_status(0)

        # Start a thread to listen for incoming data
        self.keep_running = True
        self.listener_thread = threading.Thread(target=self.receive_data, daemon=True)
        self.listener_thread.start()

    def send_data(self, event):
        message = self.input_field.get()
        message += "\n"
        data_packages = []
        for i in range(0, len(message), group_number):
            data_packages.append(message[i:(i + group_number)])
        for package in data_packages:
            frame = Frame(package, self.send_port_number)
            frame.apply_byte_stuffering()
            print('sending frame: ' + frame.get_frame_str())
            ser1.write(frame.get_frame_str().encode())
        self.input_field.delete(0, tk.END)

        self.sent_data_label.config(text=f"Sent Data: {message.strip()}")

    def receive_data(self):
        while self.keep_running:

            if ser2.in_waiting > 0:
                received_message = ser2.read(ser2.in_waiting).decode()
                frames = received_message.split(FLAG)[1:]
                data = ""
                for raw_frame in frames:
                    print('recived raw frame: ' + FLAG + raw_frame)
                    raw_frame_text = raw_frame.replace("\n", "\\n")
                    self.insert_with_highlight(f"Received raw frame: {FLAG + raw_frame_text}\n")
                    frame_data = apply_de_byte_stuffering(raw_frame)
                    end_index = frame_data.find('\n')
                    if (end_index != -1):
                        frame_data = frame_data[:end_index]
                    data += frame_data
                bytes_sent = len(data.encode())
                self.output_field.insert(tk.END, f"Data after de_byte_stuffering: {data}\n")
                self.output_field.see(tk.END)
                self.update_status(bytes_sent)

    def update_status(self, bytes_sent):
        port_speed = ser1.baudrate
        self.status_label.config(text=f"Port Speed: {port_speed} bps, Bytes Transferred: {bytes_sent}")

    def switch_ports(self):
        global ser1, ser2
        self.keep_running = False
        self.listener_thread.join()

        # Close current ports
        ser1.close()
        ser2.close()

        # Switch ports
        if ser1.port == COM1:
            self.send_port_number = 3
            ser1 = serial.Serial(COM3, baudrate=9600, timeout=1, parity=parity_options[self.parity_var.get()])
            ser2 = serial.Serial(COM4, baudrate=9600, timeout=1, parity=parity_options[self.parity_var.get()])
            self.input_label.config(text=f"Input (Send from {COM3})")
            self.output_label.config(text=f"Output (Receive on {COM4})")
        else:
            self.send_port_number = 1
            ser1 = serial.Serial(COM1, baudrate=9600, timeout=1, parity=parity_options[self.parity_var.get()])
            ser2 = serial.Serial(COM2, baudrate=9600, timeout=1, parity=parity_options[self.parity_var.get()])
            self.input_label.config(text=f"Input (Send from {COM1})")
            self.output_label.config(text=f"Output (Receive on {COM2})")

        # Restart the listening thread
        self.keep_running = True
        self.listener_thread = threading.Thread(target=self.receive_data, daemon=True)
        self.listener_thread.start()

    def set_parity(self, parity):
        # Update parity for the serial connections
        ser1.parity = parity_options[parity]
        ser2.parity = parity_options[parity]

        # Method to insert text with red highlights for "~^" and "~]"
    def insert_with_highlight(self, text):
        normal_tag = "normal_text"
        red_tag = "red_text"

    # Split the string based on "~^" and "~]"
        start = 0
        while start < len(text):
        # Find the next "~^" or "~]"
            next_red1 = text.find("~^", start)
            next_red2 = text.find("~]", start)

        # Determine the closest match
            if next_red1 == -1 and next_red2 == -1:
                next_red = -1  # No more red substrings
            elif next_red1 == -1:
                next_red = next_red2
            elif next_red2 == -1:
                next_red = next_red1
            else:
                next_red = min(next_red1, next_red2)

        # Insert normal text if there is any before the red substring
            if next_red == -1:
                self.output_field.insert(tk.END, text[start:], normal_tag)
                break
            else:
                if next_red > start:
                    self.output_field.insert(tk.END, text[start:next_red], normal_tag)

            # Insert the red substring
                self.output_field.insert(tk.END, text[next_red:next_red + 2], red_tag)

                # Move the start index after the red substring
                start = next_red + 2

if __name__ == "__main__":
    root = tk.Tk()
    app = SerialApp(root)
    root.mainloop()

    # Close the serial ports when the app is closed
    ser1.close()
    ser2.close()