import socket
import _thread
import logging

import requests

source_names_lookup_table = [
    "N.C",
    "MIC1",
    "MIC2",
    "MIC3",
    "MIC4",
    "Analog 1",
    "Analog 2",
    "Analog 3",
    "Analog 4",
    "Analog 5",
    "Analog 6",
    "Analog 7",
    "Digital 1",
    "Digital 2",
    "Digital 3",
    "Digital 4",
    "Digital 5",
    "Digital 6",
    "Digital 7",
]

mono_names_lookup_table = [
    "Stereo",
    "Mono",
    "Left",
    "Right"
]

class Channel:
    fader_percentage = 0
    fader_gain = 0,
    lights = [0, 0, 0, 0, 0, 0, 0, 0] # 0 = off, 1 = red, 2 = green
    volume = 0
    source = 0 # 0: N.C. | 1-4: Mic | 5-11: Analog | 12-18: Digital
    label = "########"
    eq_hf = 0
    eq_mf = 0
    eq_lf = 0
    gain = 0
    pan = 0.5
    dyn = 0
    aux = 0

    def __init__(self, id, mixer):
        self.mixer = mixer
        self.id = id

class Mixer:
    source_select = {
        "prg": False,
        "sub": False,
        "aux": False,
        "cue": False,
        "ext1": False,
        "ext2": False,
    }
    dim = False
    talkback = False
    volume_l = 0
    volume_r = 0
    volume = 0
    locked = False # because TKinter sucks
    # FUTURE: I dont remember what this issue was

    def __init__(self, ip, port, callbacks) -> None:
        self.callbacks = callbacks
        self.logger = logging.getLogger("mixer")
        self.packets_lookup_table = {
            b'\x80\x00': self.parse_fader_value_percentage_packet,
            b'\x80\x01': self.parse_channel_lights_packet,
            b'\x80\x0C': self.parse_channel_source_packet,
            b'\x80\x10': self.parse_small_buttons_packet,
            b'\x80\x11': self.parse_crm_value_percentage_packet,
            b'\x80\x41': self.parse_channel_label_packet,
            b'\x80\x45': self.parse_channel_gain_packet,
            b'\x80\x46': self.parse_channel_eq_hf_packet,
            b'\x80\x47': self.parse_channel_eq_mf_packet,
            b'\x80\x48': self.parse_channel_eq_lf_packet,
            b'\x80\x49': self.parse_channel_dyn_packet,
            b'\x80\x4A': self.parse_channel_aux_packet,
            b'\x80\x4B': self.parse_channel_pan_packet,
            b'\x80\x4C': self.parse_channel_fader_value_gain_packet,
            b'\x80\x4D': self.parse_crm_value_gain_packet,
            b'\x81\x00': self.parse_channel_volume_packet,
            b'\x81\x01': self.parse_channel_volume_packet,
            b'\x81\x02': self.parse_channel_volume_packet,
            b'\x81\x03': self.parse_channel_volume_packet,
            b'\x81\x04': self.parse_channel_volume_packet,
            b'\x81\x05': self.parse_channel_volume_packet,
            b'\x81\x06': self.parse_channel_volume_packet,
            b'\x81\x07': self.parse_channel_volume_packet,
            b'\x81\x08': self.parse_channel_volume_packet,
            b'\x81\x09': self.parse_channel_volume_packet,
        }
        self.channels = [Channel(i, self) for i in range(0, 8)]
        self.ip = ip
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.ip, self.port))
        self.start_listen_thread()
        pass

    def send(self, payload):
        if not self.locked:
            self.socket.send(payload)

    # FUTURE: This is a function that uses the HTTP server to restore a preset, a thing I was requested to make, I dont know if its used.
    def recall_preset(self, id):
        requests.get(f"http://{self.ip}/u_users_levels.html?RecallPreset=Preset+" + str(id))

    def send_init_command(self):
        self.send(bytes.fromhex("80fe000001"))
        pass
    
    def start_listen_thread(self):
        _thread.start_new_thread(self.listen_thread, ())
    
    def listen_thread(self):
        while True:
            data = self.socket.recv(4096)
            self.locked = True
            index = 0
            #self.logger.debug(f"data_recieved length:{len(data)}")
            
            while index < len(data):
                packet = data[index:]
                head = packet[:2]

                if head in self.packets_lookup_table:
                    index += self.packets_lookup_table[head](packet)
                else:
                    packet_dump = packet[:5].hex(" ")
                    self.logger.debug(f"unknown_packet {packet_dump}")
                    index += 5
            self.locked = False
    
    # Sets the dyn
    def set_channel_dyn(self, channel, value):
        value = int(float(value)/100 * 1023)
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x89" + channel + upper_byte + lower_byte
        )
    
    # Channel Dyn (0x00 - 0x64 = 0% - 100%)
    def parse_channel_dyn_packet(self, packet):
        channel = int(packet[2])
        value = int(packet[4])
        self.channels[channel].dyn = value
        self.logger.info(f"packet:channel_dyn channel:{channel} value={value}")
        self.callbacks["set_channel_dyn"](channel, value)
        return 5

    # Sets the gain
    def set_channel_gain(self, channel, value):
        value = int((float(value)+20)/40 * 1023)
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x85" + channel + upper_byte + lower_byte
        )

    # Channel Gain (0x00 - 0x28 = -20db - 20db)
    def parse_channel_gain_packet(self, packet):
        channel = int(packet[2])
        value = int(packet[4]) - 20
        self.channels[channel].gain = value
        self.logger.info(f"packet:channel_gain channel:{channel} value={value}")
        self.callbacks["set_channel_gain"](channel, value)
        return 5
    
    # Sets the eq_hf
    def set_channel_eq_hf(self, channel, value):
        value = int((float(value)+18)/36 * 1023)
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x86" + channel + upper_byte + lower_byte
        )
    
    
    # Equalizer High Frequency change (0x00 - 0x24 = -18db - 18db)
    def parse_channel_eq_hf_packet(self, packet):
        channel = int(packet[2])
        value = int(packet[4]) - 18
        self.channels[channel].eq_hf = value
        self.logger.info(f"packet:channel_eq_hf channel:{channel} value={value}")
        self.callbacks["set_channel_eq_hf"](channel, value)
        return 5
    
    # Sets the eq_mf
    def set_channel_eq_mf(self, channel, value):
        value = int((float(value)+18)/36 * 1023)
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x87" + channel + upper_byte + lower_byte
        )
    
    # Equalizer Medium Frequency change (0x00 - 0x24 = -18db - 18db)
    def parse_channel_eq_mf_packet(self, packet):
        channel = int(packet[2])
        value = int(packet[4]) - 18
        self.channels[channel].eq_mf = value
        self.logger.info(f"packet:channel_eq_mf channel:{channel} value={value}")
        self.callbacks["set_channel_eq_mf"](channel, value)
        return 5
    
    # Sets the eq_lf
    def set_channel_eq_lf(self, channel, value):
        value = int((float(value)+18)/36 * 1023)
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x88" + channel + upper_byte + lower_byte
        )

    # Equalizer Low Frequency change (0x00 - 0x24 = -18db - 18db)
    def parse_channel_eq_lf_packet(self, packet):
        channel = int(packet[2])
        value = int(packet[4]) - 18
        self.channels[channel].eq_lf = value
        self.logger.info(f"packet:channel_eq_lf channel:{channel} value={value}")
        self.callbacks["set_channel_eq_lf"](channel, value)
        return 5

    
    # Parse Channel volume
    # FUTURE: This code is sketchy. I never figured out exactly how the volume was sent.
    def parse_channel_volume_packet(self, packet):
        # Master L&R: 8100 - 8101
        # Individual Channels 8102 - 8109

        # Ubrukt byte 4 - 7

        channel = int(packet[1])
        upper_bits = packet[2]
        value = packet[3]

        if upper_bits & 0b1:
            value += 128
        
        if upper_bits & 0b10:
            value += 256
        
        if upper_bits & 0b100:
            value += 512
        
        if upper_bits & 0b1000:
            value -= 512
        else:
            value = 512 - value
        
        value *= -1

        if channel == 0:
            self.volume_l = value
            self.volume = (self.volume_l + self.volume_r) / 2
            #self.logger.info(f"packet:master_volume_l value:{value}")
            #self.callbacks["set_master_volume_l"](value)
            self.callbacks["set_master_volume"](1, value)
            self.callbacks["set_master_volume"](0, self.volume)
        elif channel == 1:
            self.volume_r = value
            self.volume = (self.volume_l + self.volume_r) / 2
            #self.logger.info(f"packet:master_volume_r value:{value}")
            self.callbacks["set_master_volume"](2, value)
            self.callbacks["set_master_volume"](0, self.volume)
        else:
            channel -= 2
            self.channels[channel].volume = value
            #self.logger.info(f"packet:channel_volume channel:{channel} value:{value}")
            self.callbacks["set_channel_volume"](channel, value)
        return 7
    
    # Channel AUX 0 = -140db, ? = 10db
    def parse_channel_aux_packet(self, packet):
        channel = int(packet[2])
        value = (packet[3] * 128 + packet[4]) - 140 # Range (hex) 0000 - 077F (dec) 0 - 1919, seems to skips from 0080 to 00FF?
        self.channels[channel].aux = value
        self.logger.info(f"packet:channel_aux channel:{channel} value:{value}")
        self.callbacks["set_channel_aux"](channel, value)
        return 5
    
    # Sets the pan
    def set_channel_pan(self, channel, value):
        value = int(float(value) * 1024)
        if value > 1023: value = 1023
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x8B" + channel + upper_byte + lower_byte
        )

    # Pan 0 = left, 1023 = right, 511 = Center
    def parse_channel_pan_packet(self, packet):
        channel = int(packet[2])
        value = (packet[3] * 128 + packet[4]) / 1023 # Range (hex) 0000 - 077F (dec) 0 - 1919, seems to skips from 0080 to 00FF?
        self.channels[channel].pan = value
        self.logger.info(f"packet:channel_pan channel:{channel} value:{value}")
        self.callbacks["set_channel_pan"](channel, value)
        return 5
    
    # Sets the fader percentage
    def set_fader_value_percentage(self, channel, value):
        value = int(float(value) * 1024)
        if value > 1023: value = 1023
        channel = channel.to_bytes(1, "big")
        upper_byte = (value//128).to_bytes(1, "big")
        lower_byte = (value%128).to_bytes(1, "big")
        self.send(
            b"\x80\x80" + channel + upper_byte + lower_byte
        )

    # Fader value percentage
    def parse_fader_value_percentage_packet(self, packet):
        channel = int(packet[2])
        value = (packet[3] * 128 + packet[4]) / 1023 # Range (hex) 0000 - 077F (dec) 0 - 1919, seems to skips from 0080 to 00FF?
        self.channels[channel].fader_percentage = value
        self.logger.info(f"packet:fader_value channel:{channel} value:{value}")
        self.callbacks["set_fader_value_percentage"](channel, value)
        return 5

    # Fader value gain, same as above
    def parse_channel_fader_value_gain_packet(self, packet):
        channel = int(packet[2])
        value = packet[3] * 128 + packet[4] - 140 # Kan justeres for å komme likt det som faktisk står på faderene
        self.channels[channel].fader_gain = value
        self.logger.info(f"packet:channel_fader_value_gain channel:{channel} value:{value}")
        return 5
    
    # CRM percentage?
    def parse_crm_value_percentage_packet(self, packet):
        value = (packet[3] * 128 + packet[4]) / 1023 # Range (hex) 0000 - 077F (dec) 0 - 1919, seems to skips from 0080 to 00FF?
        self.crm_value_percentage = value
        self.logger.info(f"packet:crm_value_percentage value:{value}")
        self.callbacks["set_crm_value_percentage"](value)
        return 5
    
    # CRM gain?
    def parse_crm_value_gain_packet(self, packet):
        value = packet[3] * 128 + packet[4] - 140 # Could be adjusted to align better with the faders
        self.crm_value_gain = value
        self.logger.info(f"packet:crm_value_gain value:{value}")
        return 5
    
    # Channel buttons
    def send_channel_button_press(self, channel, button):
        channel = channel.to_bytes(1, "big")
        button = button.to_bytes(1, "big")
        self.send(
            b"\x80\x81" + channel + button + b"\x01" +
            b"\x80\x81" + channel + button + b"\x00"
        )


    # Lights on-button, cue and more(?)
    def parse_channel_lights_packet(self, packet):
        channel = int(packet[2])
        button = int(packet[3])
        value = int(packet[4])
        self.channels[channel].lights[button] = value
        self.logger.info(f"packet:channel_lights channel:{channel} light:{button} value:{value}")
        self.callbacks["set_channel_lights"](channel, button, value)
        return 5

    # Channel label, Unused byte 3!
    def parse_channel_label_packet(self, packet):
        channel = int(packet[2])
        label = packet[4:12].decode()
        self.channels[channel].label = label
        self.logger.info(f"packet:channel_label channel:{channel} label:{label}")
        self.callbacks["set_channel_label"](channel, label)
        return 12
    
    # Sets the channel source with ID
    def set_channel_source(self, channel, target_src):
        channel_byte = channel.to_bytes(1, "big")
        src = self.channels[channel].source
        payload = b""
        while src < target_src:
            payload += b"\x80\xC0" + channel_byte + b"\x00\x01"
            src += 1
        
        while src > target_src:
            payload += b"\x80\xC0" + channel_byte + b"\x00\x00"
            src -= 1
        
        self.send(payload)
        

    # Channel source, Unused byte 3!
    def parse_channel_source_packet(self, packet):
        channel = int(packet[2])
        source = int(packet[4])
        self.channels[channel].source = source
        self.logger.info(f"packet:channel_source channel:{channel} source:{source_names_lookup_table[source]}")
        self.callbacks["set_channel_source"](channel, source)
        return 5

    # Sends a packet to press the small buttons
    def send_small_button_press(self, id):
        id = id.to_bytes(1, "big")
        self.send(
            b"\x80\x90\x00" + (id) + b"\x01\x80\x90\x00" + (id) + b"\x00"
        )
    
    # Sends a packet to press the small buttons
    def toggle_talkback(self):
        self.send(
            b"\x80\x90\x00\x13" + b"\x00" if self.talkback else b"\x01"
        )

    # Small buttons on side
    def parse_small_buttons_packet(self, packet):
        button = int(packet[3])
        value = bool(packet[4])
        
        # Source Select
        if 12 <= button <= 17:
            src = ["prg", "sub", "aux", "cue", "ext1", "ext2"][button - 12]
            self.source_select[src] = value
            self.logger.info(f"packet:small_button source:{src}:{'on' if value else 'off'}")
        
        # Dim and talkback button
        if button == 18:
            self.dim = value
            self.logger.info(f"packet:small_button dim:{'on' if value else 'off'}")
        if button == 19:
            self.talkback = value
            self.logger.info(f"packet:small_button talkback:{'on' if value else 'off'}")
        
        self.callbacks["set_small_button"](button, value)
        return 5