#!/usr/bin/env python

import zmq
import time
import random
import signal
import threading

random.seed(0)
current_mouse = None
score = 0
lock = threading.Lock()
TIMEOUT = 5
CHECK_TIMEOUT = 5
N_AGENT = 3

class TimeoutException(Exception): pass

def timeout_handler(signum, frame):
    raise TimeoutException()

def check_token(pub, sub):
    global current_mouse
    while True:
        # timeout
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(CHECK_TIMEOUT)
        try:
            for agent in range(1, N_AGENT + 1):
                publisher.send_string("%dcheck" % agent)
                message = subscriber.recv()
                assert message == "%dyes" % agent
        except TimeoutException:
            print("Timeout")
            continue


def set_mouse(pub, sub):
    while True:
        global current_mouse, score
        current_mouse = random.randint(1, N_AGENT)
        publisher.send_string("%d: " % current_mouse + "set")
        print("Current mouse: %d" % current_mouse + "score: %d" % score)
        message = subscriber.recv()
        assert message == "%d" % current_mouse

if __name__ == '__main__':
    context = zmq.Context()
    publisher = context.socket(zmq.PUB)
    publisher.connect("tcp://localhost:5556")
    
    subscriber = context.socket(zmq.SUB)
    subscriber.connect("tcp://localhost:5555")
    subscriber.setsockopt_string(zmq.SUBSCRIBE, "")
    
    time.sleep(0.5)
    
    current_mouse = random.randint(1, N_AGENT)
    while True:
        message = "%dt: " % current_mouse + "set"
        print(message)
        publisher.send_string(message)
        print("Current mouse: %d" % current_mouse + "; Score: %d" % score)
        response = subscriber.recv().decode()
        while response != ("%dr" % current_mouse) :
            response = subscriber.recv().decode()
        print("recv: ", response)
        if 'hit' in response:
            score += 1 if '+1' in message else -1
        current_mouse = random.randint(1, N_AGENT)

