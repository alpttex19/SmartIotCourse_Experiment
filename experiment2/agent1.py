import zmq
import sys
import time
from random import randint

# num_agents = 3
broker_ip = sys.argv[1]
agent_id = int(sys.argv[2])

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
proximity_data = 0
proximity_lock = threading.Lock()

def read_proxmity():
    global proximity_data
    while True:
        proximity_lock.acquire()
        proximity_data = apds.readProximity()
        proximity_lock.release() 

proximity_thread = threading.Thread(target=read_proxmity)
proximity_thread.daemon = True
proximity_thread.start()

#----- TOKEN -----# 

class Token(object):
    def __init__(self):
        self.value = False
        self.lock = threading.Lock()

    def set(self):
        self.lock.acquire()
        self.value = True
        self.lock.release()

    def clear(self):
        self.lock.acquire()
        self.value = False
        self.lock.release()
    
    def get(self):
        self.lock.acquire()
        value = self.value
        self.lock.release()
        return value

FAKE_RATE = 0.2
MOUSE_COLOR = (0, 255, 0)
FAKE_COLOR = (255, 0, 0)
PROX_THR = 100
TIMEOUT = 5

def check_proximity():
    global proximity_data
    import signal
    class TimeoutException(Exception): pass
    def timeout_handler(signum, frame):
        raise TimeoutException()
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(TIMEOUT)
    try:
        while True:
            proximity_lock.acquire()
            proximity = proximity_data
            proximity_lock.release()
            if proximity > PROX_THR:
                return True
    finally:
        signal.alarm(0)
        return False

########################

def main(agent_id):
    context = zmq.Context()
    publisher = context.socket(zmq.PUB)
    publisher.connect("tcp://%s:5556" % broker_ip)

    subscriber = context.socket(zmq.SUB)
    subscriber.connect("tcp://%s:5555" % broker_ip)
    subscriber.setsockopt_string(zmq.SUBSCRIBE, str(agent_id))
    import random 
    random.seed(0)

    while True:
        message = subscriber.recv()
        print('%dr: %s' % (agent_id, message))
        if not message.startswith('%dt' % agent_id):
            continue
        # YOUR CODE HERE: add code for the sensors and LED HAT

        mouse_token = Token()
        if message.endswith('set'):
            mouse_token.set()
            fake_mouse = random.random() < FAKE_RATE
            pixel = random.randint(0, N_PIXELS - 1)
            set_led_color(pixel, MOUSE_COLOR if not fake_mouse else FAKE_COLOR)
            hit = check_proximity()
            mouse_token.clear()
            response = 'hit' if hit else 'miss'
            response += '+1' if not fake_mouse and hit else '-1'
        elif message.endswith('reset'):
            mouse_token.clear()
            response = 'reset'
        elif message.endswith('check'):
            response = 'yes' if mouse_token.get() else 'no'
        else:
            response = 'error'

        publisher.send_string('%dr: %s' % (agent_id, response))


main(agent_id)
