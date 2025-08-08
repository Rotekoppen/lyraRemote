from lyramixer import Mixer
from mixergui import MixerWindow, source_names_lookup_table, mono_names_lookup_table
import time
import logging

mixer_ip = "XXX.XXX.XXX.XXX"
mixer_port = 20000

logging.basicConfig(
    level=logging.DEBUG
)

def set_channel_label(channel, label):
    g.channels[channel].label.config(text=label)

def set_channel_lights(channel, button, value):
    match button:
        case 1:
            g.channels[channel].cue_button.configure(
                bootstyle=("danger" if bool(value) else "secondary")
            )
        case 2:
            g.channels[channel].on_button.configure(bootstyle=(
                "danger" if value==1 else
                ("success" if value==2 else "secondary"))
            )
        case 3:
            g.channels[channel].panelOther.mono.configure(text=mono_names_lookup_table[value])
        case 4:
            g.channels[channel].panelEq.eq_enabled.configure(
                bootstyle=("primary" if value==1 else "secondary"),
                text=("EQ Enabled" if value==1 else "EQ Disabled")
            )
        case 5:
            g.channels[channel].panelOther.prg.configure(
                bootstyle=("primary" if value==1 else "secondary")
            )
        case 6:
            g.channels[channel].panelOther.sub.configure(
                bootstyle=("primary" if value==1 else "secondary")
            )
        case _:
            pass
    pass

def set_fader_value_percentage(channel, value):
    g.channels[channel].panelMain.fader.set(value)
    if value > 0.8:
        g.channels[channel].panelMain.fader.configure(bootstyle="danger")
    elif value > 0.7:
        g.channels[channel].panelMain.fader.configure(bootstyle="warning")
    elif value > 0:
        g.channels[channel].panelMain.fader.configure(bootstyle="primary")
    else:
        g.channels[channel].panelMain.fader.configure(bootstyle="secondary")

def set_crm_value_percentage(value):
    g.crm.configure(amountused=value * 128)
    if value > 0.47:
        g.crm.configure(bootstyle="danger")
    elif value > 0.3:
        g.crm.configure(bootstyle="warning")
    else:
        g.crm.configure(bootstyle="primary")

def set_small_button(button, value):
    if 12 <= button <= 19:
        button = [g.prg, g.sub, g.aux, g.cue, g.ext1, g.ext2, g.dim, g.tb][button - 12]

        button.configure(
            bootstyle=("primary" if bool(value) else "secondary")
        )
    pass

def set_channel_volume(channel, value):
    g.channels[channel].panelMain.volume.configure(value=(value+24)/0.36)

def set_master_volume(panning, value): # Main = 0, L = 1, R = 2
    if panning == 1:
        g.volume_l.configure(value=(value+24)/0.36)
    if panning == 2:
        g.volume_r.configure(value=(value+24)/0.36)

def set_channel_eq_hf(channel, value):
    g.channels[channel].panelEq.hf_scale.set(value)
    g.channels[channel].panelEq.hf_value_label.configure(text=str(value) + " db")
    g.channels[channel].panelEq.hf_scale.configure(bootstyle="secondary" if value == 0 else "primary")

def set_channel_eq_mf(channel, value):
    g.channels[channel].panelEq.mf_scale.set(value)
    g.channels[channel].panelEq.mf_value_label.configure(text=str(value) + " db")
    g.channels[channel].panelEq.mf_scale.configure(bootstyle="secondary" if value == 0 else "primary")

def set_channel_eq_lf(channel, value):
    g.channels[channel].panelEq.lf_scale.set(value)
    g.channels[channel].panelEq.lf_value_label.configure(text=str(value) + " db")
    g.channels[channel].panelEq.lf_scale.configure(bootstyle="secondary" if value == 0 else "primary")

def set_channel_gain(channel, value):
    g.channels[channel].panelEq.gain_scale.set(value)
    g.channels[channel].panelEq.gain_value_label.configure(text=str(value) + " db")
    g.channels[channel].panelEq.gain_scale.configure(bootstyle="secondary" if value == 0 else "primary")

def set_channel_source(channel, source):
    g.channels[channel].panelOther.src.configure(text=source_names_lookup_table[source])

def set_channel_pan(channel, value):
    value = round((value - 0.5) * 2, 2)
    g.channels[channel].panelOther.pan_scale.set(value)
    g.channels[channel].panelOther.pan_value_label.configure(text=str(value))
    g.channels[channel].panelOther.pan_scale.configure(bootstyle="secondary" if value == 0 else "primary")

def set_channel_aux(channel, value):
    g.channels[channel].panelOther.aux_scale.set(value)
    g.channels[channel].panelOther.aux_value_label.configure(text=str(value) + " db")
    g.channels[channel].panelOther.aux_scale.configure(bootstyle="secondary" if value < -139 else "primary")

def set_channel_dyn(channel, value):
    g.channels[channel].panelOther.dyn_scale.set(value)
    g.channels[channel].panelOther.dyn_value_label.configure(text=str(value) + "%")
    g.channels[channel].panelOther.dyn_scale.configure(bootstyle="secondary" if value == 0 else "primary")


callbacks = {
    "set_channel_label": set_channel_label,
    "set_channel_lights": set_channel_lights,
    "set_fader_value_percentage": set_fader_value_percentage,
    "set_crm_value_percentage": set_crm_value_percentage,
    "set_small_button": set_small_button,
    "set_channel_volume": set_channel_volume,
    "set_master_volume": set_master_volume,
    "set_channel_eq_hf": set_channel_eq_hf,
    "set_channel_eq_mf": set_channel_eq_mf,
    "set_channel_eq_lf": set_channel_eq_lf,
    "set_channel_gain": set_channel_gain,
    "set_channel_source": set_channel_source,
    "set_channel_pan": set_channel_pan,
    "set_channel_aux": set_channel_aux,
    "set_channel_dyn": set_channel_dyn
}

m = Mixer(mixer_ip, mixer_port, callbacks)
g = MixerWindow(m)

m.send_init_command()
g.mainloop()

# FUTURE: I dont remember what this does, it seems harmless,
# but im scared to remove it in case it breaks something
def none(a="", b="", c=""):
    pass

callbacks = {
    "set_channel_label": none,
    "set_channel_lights": none,
    "set_fader_value_percentage": none,
    "set_crm_value_percentage": none,
    "set_small_button": none,
    "set_channel_volume": none,
    "set_master_volume": none,
    "set_channel_eq_hf": none,
    "set_channel_eq_mf": none,
    "set_channel_eq_lf": none,
    "set_channel_gain": none,
    "set_channel_source": none,
    "set_channel_pan": none,
    "set_channel_aux": none,
    "set_channel_dyn": none
}