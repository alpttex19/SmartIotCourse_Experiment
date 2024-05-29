# import zmq
import sys
import os
import time
from random import randint

N_AGENT = 3
# broker_ip = sys.argv[1]
# agent_id = int(sys.argv[1])
node_name = os.getenv("MY_NODE_NAME")
agent_id = int(node_name[-1] if node_name is not None else 1)

###### INITIALIZE ######

#----- LED HAT -----#

from rpi_ws281x import Adafruit_NeoPixel, Color

LED_COLOR      = (0, 0, 0) # color of active LED
LED_COUNT      = 32      # Number of LED pixels.
LED_PIN        = 18      # GPIO pin connected to the pixels (must support PWM!).
LED_FREQ_HZ    = 800000  # LED signal frequency in hertz (usually 800khz)
LED_DMA        = 10       # DMA channel to use for generating signal (try 5)
LED_BRIGHTNESS = 10    # Set to 0 for darkest and 255 for brightest
LED_INVERT     = False   # True to invert the signal (when using NPN transistor level shift)

strip = Adafruit_NeoPixel(LED_COUNT, LED_PIN, LED_FREQ_HZ, LED_DMA, LED_INVERT, LED_BRIGHTNESS)
strip.begin()
N_PIXELS       = strip.numPixels()

def set_led_color(pixel, color):
    for i in range(N_PIXELS):
        if i != pixel:
            strip.setPixelColor(i, Color(0, 0, 0))
        else:
            strip.setPixelColor(i, Color(*color))
    strip.show()

def clear_led():
    for i in range(N_PIXELS):
        strip.setPixelColor(i, Color(0, 0, 0))
    strip.show()

#----- PROXIMITY SENSOR -----#

import smbus
import RPi.GPIO as GPIO
from apds9960.const import *
from apds9960 import APDS9960

def intH(channel):
    print("INTERRUPT")

port = 1
bus = smbus.SMBus(port)
apds = APDS9960(bus)
GPIO.setmode(GPIO.BOARD)
GPIO.setup(7, GPIO.IN)
GPIO.add_event_detect(7, GPIO.FALLING, callback = intH)
apds.setProximityIntLowThreshold(50)
apds.enableProximitySensor()

import threading
prox_run = True
prox_data = 0
PROX_THR = 100
prox_state = False
prox_pstate = False
# The lock is not used becuz only one thread writes these variables
# prox_lock = threading.Lock()

def prox_read():
    global prox_data, prox_state, prox_pstate, prox_run
    while prox_run:
        # prox_lock.acquire()
        prox_pstate = prox_state
        prox_data = apds.readProximity()
        prox_state = prox_data > PROX_THR
        time.sleep(0.1)
        # prox_lock.release() 

proximity_thread = threading.Thread(target=prox_read)
# proximity_thread.daemon = True
proximity_thread.start()

# ----- broadcast ----- #

def broadcast(message):
    for agent in range(1, N_AGENT + 1):
        print(str(agent) + " " + message)

def receive():
    message = input()
    while message.split()[1] != str(agent_id):
        message = input()
    session = message.split()[0] + " "
    return message.replace(session, "")

# ----- CONSTANTS ----- #

FAKE_RATE = 0.2
MOUSE_COLOR = (0, 255, 0)
FAKE_COLOR = (255, 0, 0)
TIMEOUT = 5
TRIGGER_AGENT = 3

########################

def main(agent_id):
    
    print("Agent" + str(agent_id) + " is ready to receive")
    clear_led()
    # set_led_color(0, MOUSE_COLOR)
    # global prox_data
    # print(prox_data)
    import random 
    random.seed(0)

    if agent_id == TRIGGER_AGENT:
        next_agent = random.randint(1, N_AGENT)
        message = str(next_agent) + " 0 -1"
        broadcast(message)
        print(f"Agent {agent_id} send: " + message)
        time.sleep(2)
    

    while True:
        message = receive()

        # YOUR CODE HERE: add code for the sensors and LED HAT
        score = int(message.split(" ")[2])
        duration = float(message.split(" ")[3])
        if duration > 0:
            print(f"Score: {score}; Time: {duration}")
        target = int(message.split(" ")[1])
        if agent_id != target:
            continue
        is_fake = random.random() < FAKE_RATE
        tic = time.time()
        flag = False
        pixel = random.randint(0, N_PIXELS - 1)
        set_led_color(pixel, MOUSE_COLOR if not is_fake else FAKE_COLOR)

        while time.time() - tic < TIMEOUT:
            if prox_state and not prox_pstate:
                flag = True
                duration = time.time() - tic
                break

        clear_led()
        next_agent = random.randint(1, N_AGENT)
        if flag:
            score += -1 if is_fake else 1
        time.sleep(0.5)
        message = str(next_agent) + " " + str(score) + " %.1f" % duration
        broadcast(message)
        print(f"Agent {agent_id} send: " + message)

main(agent_id)
