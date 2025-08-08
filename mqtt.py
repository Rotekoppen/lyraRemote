from lyramixer import Mixer
import logging
import paho.mqtt.client as mqtt

logging.basicConfig(
    level=logging.DEBUG
)

def on_connect(client, userdata, flags, rc):
    #print("Connected with result code "+str(rc))
    #client.subscribe("$SYS/#")
    pass

def on_message(client, userdata, msg):
    #print(msg.topic+" "+str(msg.payload))
    pass

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set("USERNAME", "PASSWORD*")
client.connect("xxx.xxx.xxx.xxx", 1883, 60)

mixer_ip = "XXX.XXX.XXX.XXX"
mixer_port = 20000


def set_channel_label(channel, label):
    client.publish(f"lyra/channel_{channel}/label", label)

def set_channel_lights(channel, button, value):
    match button:
        case 1:
            client.publish(f"lyra/channel_{channel}/light_cue", value)
        case 2:
            client.publish(f"lyra/channel_{channel}/light_on", value)
        case 3:
            client.publish(f"lyra/channel_{channel}/light_stereo", value)
        case 4:
            client.publish(f"lyra/channel_{channel}/light_eq", value)
        case 5:
            client.publish(f"lyra/channel_{channel}/light_prg", value)
        case 6:
            client.publish(f"lyra/channel_{channel}/light_sub", value)
        case _:
            pass
    pass

def none(a="", b="", c=""):
    pass

callbacks = {
    "set_channel_label": set_channel_label,
    "set_channel_lights": set_channel_lights,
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

m = Mixer(mixer_ip, mixer_port, callbacks)

# Start infinite loop
m.send_init_command()
client.loop_forever()
