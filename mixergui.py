import base64
import locale
import os
locale.setlocale(locale.LC_ALL, 'nb_NO.utf8')   # error!
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import logging
from lyramixer import source_names_lookup_table, mono_names_lookup_table
import pkgutil
icon = base64.b64decode("""AAABAAEAEBAQAAEABAAoAQAAFgAAACgAAAAQAAAAIAAAAAEABAAAAAAAgAAAAAAAAAAAAAAAEAAA
AAAAAACWlpYA////AACzLQAAAP8AANX/AFdXVwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAERERERERERERARABEiESIREBERESIRIhEQEQARIhEiERAREREiESIREBERES
IRIhEREQARIhEiERURERERERERVVEREUQRRBFVURERRBFEEVVRABFEEUQRFREREUQRRBERERERER
ERERAREREzETMREBEAETMRMxEREREREREREAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA""")

logger = logging.getLogger("gui")

large_font = ("Consolas", 16)

class ChannelPanel:
    def __init__(self, master):
        self.frame = ttk.Frame(master=master.frame, padding=(0, 4, 0, 0), height=300)

class ChannelPanelEq(ChannelPanel):
    def __init__(self, master, mixer, channel):
        super().__init__(master)
        self.eq_enabled = ttk.Button(self.frame, text="EQ Disabled", bootstyle="secondary", command=lambda: mixer.send_channel_button_press(channel, 4))
        self.eq_enabled.grid(sticky=EW, row=0, column=0, columnspan=2)

        self.hf_label = ttk.Label(self.frame, text="High")
        self.hf_label.grid(sticky=EW, row=1, column=0)
        self.hf_value_label = ttk.Label(self.frame, width=8, text="0 db")
        self.hf_value_label.grid(sticky=NSEW, row=1, column=1)

        self.hf_scale = ttk.Scale(self.frame, from_=-18, to=18, length=124, command=lambda value: mixer.set_channel_eq_hf(channel, value))
        self.hf_scale.grid(sticky=EW, row=2, column=0, columnspan=2)

        self.mf_label = ttk.Label(self.frame, text="Med.")
        self.mf_label.grid(sticky=EW, row=3, column=0)
        self.mf_value_label = ttk.Label(self.frame, width=8, text="0 db")
        self.mf_value_label.grid(sticky=NSEW, row=3, column=1)

        self.mf_scale = ttk.Scale(self.frame, from_=-18, to=18, length=124, command=lambda value: mixer.set_channel_eq_mf(channel, value))
        self.mf_scale.grid(sticky=EW, row=4, column=0, columnspan=2)

        self.lf_label = ttk.Label(self.frame, text="Low")
        self.lf_label.grid(sticky=EW, row=5, column=0)
        self.lf_value_label = ttk.Label(self.frame, width=8, text="0 db")
        self.lf_value_label.grid(sticky=NSEW, row=5, column=1)

        self.lf_scale = ttk.Scale(self.frame, from_=-18, to=18, length=124, command=lambda value: mixer.set_channel_eq_lf(channel, value))
        self.lf_scale.grid(sticky=EW, row=6, column=0, columnspan=2)

        separator = ttk.Frame(self.frame, height=16)
        separator.grid()

        self.gain_label = ttk.Label(self.frame, text="Gain")
        self.gain_label.grid(sticky=EW, row=8, column=0)
        self.gain_value_label = ttk.Label(self.frame, width=8, text="0 db")
        self.gain_value_label.grid(sticky=NSEW, row=8, column=1)

        self.gain_scale = ttk.Scale(self.frame, from_=-20, to=20, length=124, command=lambda value: mixer.set_channel_gain(channel, value))
        self.gain_scale.grid(sticky=EW, row=9, column=0, columnspan=2)

class ChannelPanelMain(ChannelPanel):
    def __init__(self, master, mixer, channel):
        super().__init__(master)
        self.volume = ttk.Progressbar(self.frame, orient=VERTICAL, value=0, length=296)
        self.volume.grid(sticky=EW, row=0, column=0, rowspan=9)
        self.fader = ttk.Scale(
            self.frame,
            orient=VERTICAL,
            from_=1,
            to=0,
            length=296,
            command=lambda value: mixer.set_fader_value_percentage(channel, value),
            bootstyle="secondary",
        )
        text = [7, 0, -5, -10, -20, -30, -40, -60]
        self.labels = []
        for i in range(0, len(text)):
            label = ttk.Label(self.frame, text=str(text[i]), anchor=CENTER, width=3)
            label.grid(sticky=NSEW, row=i, column=1)
            self.labels.append(label)
        self.fader.grid(sticky=EW, row=0, column=2, rowspan=9)
        self.labels[0].configure(padding=5)
        self.labels[1].configure(padding=5)

class ChannelPanelOther(ChannelPanel):
    def __init__(self, master, mixer, channel):
        super().__init__(master)
        self.src_menu = ttk.Menu(self.frame)
        self.src = ttk.Menubutton(self.frame, bootstyle="secondary", menu=self.src_menu, text=source_names_lookup_table[0])
        self.src.grid(sticky=EW, columnspan=2)

        self.mono_menu = ttk.Menu(self.frame)
        self.mono = ttk.Menubutton(self.frame, bootstyle="secondary", menu=self.mono_menu, text=mono_names_lookup_table[0])
        self.mono.grid(sticky=EW, columnspan=2)
        
        def add_menu_option(i):
            label = source_names_lookup_table[i]
            self.src_menu.add_command(label=label, command=lambda: self.src.configure(text=label) or mixer.set_channel_source(channel, i))
        
        for i in range(0, len(source_names_lookup_table)):
            add_menu_option(i)
        
        def add_menu_option(i):
            label = mono_names_lookup_table[i]
            self.mono_menu.add_command(label=label, command=lambda: self.mono.configure(text=label))
        
        for i in range(0, len(mono_names_lookup_table)):
            add_menu_option(i)
        
        self.prg = ttk.Button(self.frame, text="PRG", bootstyle="secondary", command=lambda: mixer.send_channel_button_press(channel, 5))
        self.prg.grid(row=2, column=0, sticky=EW)
        self.sub = ttk.Button(self.frame, text="SUB", bootstyle="secondary", command=lambda: mixer.send_channel_button_press(channel, 6))
        self.sub.grid(row=2, column=1, sticky=EW)

        self.pan_label = ttk.Label(self.frame, text="Pan")
        self.pan_label.grid(sticky=EW, row=3, column=0)
        self.pan_value_label = ttk.Label(self.frame, width=8, text="0")
        self.pan_value_label.grid(sticky=NSEW, row=3, column=1)

        self.pan_scale = ttk.Scale(self.frame, from_=-1, to=1, length=124, bootstyle="secondary", command=lambda value: mixer.set_channel_pan(channel, float(value) / 2 + 0.5))
        self.pan_scale.grid(sticky=EW, columnspan=2)

        self.aux_label = ttk.Label(self.frame, text="Aux")
        self.aux_label.grid(sticky=EW, row=5, column=0)
        self.aux_value_label = ttk.Label(self.frame, width=8, text="0 db")
        self.aux_value_label.grid(sticky=NSEW, row=5, column=1)

        self.aux_scale = ttk.Scale(self.frame, from_=-140, to=10, length=124, bootstyle="primary")
        self.aux_scale.grid(sticky=EW, row=6, column=0, columnspan=2)

        self.dyn_label = ttk.Label(self.frame, text="Dyn")
        self.dyn_label.grid(sticky=EW, row=7, column=0)
        self.dyn_value_label = ttk.Label(self.frame, width=8, text="0%")
        self.dyn_value_label.grid(sticky=NSEW, row=7, column=1)

        self.dyn_scale = ttk.Scale(self.frame, from_=0, to=100, length=124, bootstyle="secondary", command=lambda value: mixer.set_channel_dyn(channel, value))
        self.dyn_scale.grid(sticky=EW, row=8, column=0, columnspan=2)


class ChannelFrame:
    def __init__(self, master, text, mixer, channel) -> None:
        self.frame = ttk.Labelframe(master, text=text, padding=4)
        self.label = ttk.Label(self.frame, text="  N.C.  ", font=large_font)
        self.label.grid()
        self.cue_button = ttk.Button(self.frame, text="CUE", bootstyle="secondary", command=lambda: mixer.send_channel_button_press(channel, 1))
        self.cue_button.grid(sticky=EW)
        self.on_button = ttk.Button(self.frame, text="ON", bootstyle="secondary", command=lambda: mixer.send_channel_button_press(channel, 2))
        self.on_button.grid(sticky=EW)
        self.panelMain = ChannelPanelMain(self, mixer, channel)
        self.panelMain.frame.grid(sticky=NS, row=4, column=0)
        self.panelEq = ChannelPanelEq(self, mixer, channel)
        self.panelOther = ChannelPanelOther(self, mixer, channel)
        self.panels = [self.panelMain, self.panelEq, self.panelOther]
        pass

class MixerWindow:
    def __init__(self, mixer) -> None:
        # FUTURE: A lot of issues with this part of the code, especially when building an exe with an icon.
        # I left it in the state it was

        self.window = ttk.Window(themename="darkly")
        self.window.title("LyraRemote")
        self.window.wm_minsize(1375, 444) # Minimum size for the window
        #self.window.iconbitmap(icon)
        #self.window.tk.call('wm', 'iconphoto', self.window._w, tk.BitmapImage(data=icon))
        tempFile= "tmp-icon.ico"
        iconfile= open(tempFile,"wb")
        ## Extract the icon
        iconfile.write(icon)
        iconfile.close()
        self.window.iconbitmap(tempFile)
        ## Delete the tempfile
        os.remove(tempFile)
        self.frame = ttk.Frame(self.window, padding=4)
        self.frame.pack(expand=True)

        self.channels = []

        for i in range(1, 9):
            frame = ChannelFrame(self.frame, "Channel "+str(i), mixer, i-1)
            frame.frame.pack(expand=True, side = LEFT, fill=BOTH)
            
            separator = ttk.Frame(self.frame, width=8)
            separator.pack(side=LEFT)
            self.channels.append(frame)

        self.side_frame = ttk.Frame(self.frame)
        self.side_frame.pack(expand=True, side = LEFT, fill=BOTH)

        self.settings_frame = ttk.LabelFrame(self.side_frame, text="Control.", padding=4)
        self.settings_frame.pack(expand=True, fill=BOTH)

        def set_panel(id):
            for c in self.channels:
                for p in c.panels:
                    p.frame.grid_remove()
        
            for c in self.channels:
                c.panels[id].frame.grid(sticky=NS, row=4, column=0)
            
            buttons = [self.main, self.eq, self.other]
            for b in buttons:
                b.configure(bootstyle="secondary")
            
            buttons[id].configure(bootstyle="primary")

        self.main = ttk.Button(self.settings_frame, text="MAIN", bootstyle="primary", command=lambda: set_panel(0) )
        self.main.grid(sticky=NSEW, row=0, column=0, columnspan=2)
        self.eq = ttk.Button(self.settings_frame, text="EQ", bootstyle="secondary", command=lambda: set_panel(1))
        self.eq.grid(sticky=NSEW, row=1, column=0)
        self.other = ttk.Button(self.settings_frame, text="OTHER", bootstyle="secondary", command=lambda: set_panel(2))
        self.other.grid(sticky=NSEW, row=1, column=1)
        self.reset = ttk.Button(self.settings_frame, text="RESET", bootstyle="secondary", command=lambda: mixer.recall_preset(1))
        self.reset.grid(sticky=NSEW, row=2, column=0, columnspan=2)

        self.source_select_frame = ttk.LabelFrame(self.side_frame, text="Source", padding=4)
        self.source_select_frame.pack()

        self.prg = ttk.Button(self.source_select_frame, text="PRG", bootstyle="secondary", command=lambda: mixer.send_small_button_press(12))
        self.prg.grid(sticky=NSEW, row=0, column=0)
        self.sub = ttk.Button(self.source_select_frame, text="SUB", bootstyle="secondary", command=lambda: mixer.send_small_button_press(13))
        self.sub.grid(sticky=NSEW, row=0, column=1)
        self.aux = ttk.Button(self.source_select_frame, text="AUX", bootstyle="secondary", command=lambda: mixer.send_small_button_press(14))
        self.aux.grid(sticky=NSEW, row=1, column=0)
        self.cue = ttk.Button(self.source_select_frame, text="CUE", bootstyle="secondary", command=lambda: mixer.send_small_button_press(15))
        self.cue.grid(sticky=NSEW, row=1, column=1)
        self.ext1 = ttk.Button(self.source_select_frame, text="EXT1", bootstyle="secondary", command=lambda: mixer.send_small_button_press(16))
        self.ext1.grid(sticky=NSEW, row=2, column=0)
        self.ext2 = ttk.Button(self.source_select_frame, text="EXT2", bootstyle="secondary", command=lambda: mixer.send_small_button_press(17))
        self.ext2.grid(sticky=NSEW, row=2, column=1)


        self.output_frame = ttk.LabelFrame(self.side_frame, text="Output", padding=(6, 4, 4, 4))
        self.output_frame.pack(expand=True, fill=BOTH)

        self.dim = ttk.Button(self.output_frame, text=" DIM ", bootstyle="secondary", command=lambda: mixer.send_small_button_press(18))
        self.dim.grid(sticky=NSEW, row=0, column=0,)
        self.tb = ttk.Button(self.output_frame, text="  TB  ", bootstyle="secondary", command=lambda: mixer.toggle_talkback())
        self.tb.grid(sticky=NSEW, row=0, column=1)
        self.crm = ttk.Meter(self.output_frame,
            metersize=80,
            padding=4,
            amountused=0,
            metertype="semi",
            subtext="CRM",
            showtext=False,
            amounttotal=128,
            interactive=False,
        )
        self.crm.grid(sticky=EW, row=1, column=0, columnspan=2)


        separator = ttk.Frame(self.frame, width=8)
        separator.pack(side=LEFT)

        self.master = ttk.LabelFrame(self.frame, text="Master", padding=4)
        self.master.pack(expand=True, side = LEFT, fill=BOTH)

        self.volume_r = ttk.Progressbar(self.master, orient=VERTICAL, value=0, length=400)
        self.volume_r.grid(sticky=EW, row=0, column=0, rowspan=9)

        self.volume_l = ttk.Progressbar(self.master, orient=VERTICAL, value=0, length=400)
        self.volume_l.grid(sticky=EW, row=0, column=2, rowspan=9)

        text = [10, 5, 0, -5, -10, -20, -30, -40, -60]
        self.volume_labels = []
        for i in range(0,9):
            label = ttk.Label(self.master, text=str(text[i]), anchor=CENTER, width=6)
            label.grid(sticky=NSEW, row=i, column=1)
            self.volume_labels.append(label)

        #self.window.grid()
        pass

    def mainloop(self):
        self.window.mainloop()