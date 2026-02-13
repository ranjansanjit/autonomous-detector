# Detect USB & new software (Linux-focused demo)
import subprocess

def detect_usb():
    return subprocess.getoutput("lsusb")

if __name__ == "__main__":
    print(detect_usb())
