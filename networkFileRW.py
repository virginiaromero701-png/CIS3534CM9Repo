#!/usr/bin/env python3
# networkFileRW.py
# Virginia Edwards
# Update routers and switches;
# read equipment from a file, write updates & errors to file

##---->>>> Use a try/except clause to import the JSON module
try:
    import json
except ImportError:
    print("The json module is required but not available.")
    raise

##---->>>> Create file constants for the file names; file constants can be reused
##         There are 2 files to read this program: equip_r.txt and equip_s.txt
##         There are 2 files to write in this program: updated.txt and invalid.txt
ROUTERS_FILE = "equip_r.txt"
SWITCHES_FILE = "equip_s.txt"
UPDATED_FILE = "updated.txt"
INVALID_FILE = "invalid.txt"

#prompt contants
UPDATE = "\nWhich device would you like to update "
QUIT = "(enter x to quit)? "
NEW_IP = "What is the new IP address (111.111.111.111) "
SORRY = "Sorry, that is not a valid IP address\n"

#function to get valid device
def getValidDevice(routers, switches):
    validDevice = False
    while not validDevice:
        device = input(UPDATE + QUIT).lower()
        if device in routers or device in switches or device == "x":
            return device  
        else:
            print("That device is not in the network inventory.")

#function to get valid IP address
def getValidIP(invalidIPCount, invalidIPAddresses):
    validIP = False
    while not validIP:
        ipAddress = input(NEW_IP)
        octets = ipAddress.split('.')
        # basic dotted-quad check: 4 parts, each 0-255
        ok = len(octets) == 4
        if ok:
            for byte in octets:
                try:
                    n = int(byte)
                    if n < 0 or n > 255:
                        ok = False
                        break
                except ValueError:
                    ok = False
                    break
        if ok:
            validIP = True
        else:
            invalidIPCount += 1
            invalidIPAddresses.append(ipAddress)
            print(SORRY)
    return ipAddress, invalidIPCount

def main():
    ##---->>>> read the router and switch files using json.load
    try:
        with open(ROUTERS_FILE, encoding="utf-8") as fr:
            routers = json.load(fr)
    except FileNotFoundError:
        print(f"Missing file: {ROUTERS_FILE}. Make sure it is in the same folder.")
        return

    try:
        with open(SWITCHES_FILE, encoding="utf-8") as fs:
            switches = json.load(fs)
    except FileNotFoundError:
        print(f"Missing file: {SWITCHES_FILE}. Make sure it is in the same folder.")
        return

    #results go in a dictionary 
    updated = {}
    #results go in a list 
    invalidIPAddresses = []

    #accumulators
    devicesUpdatedCount = 0
    invalidIPCount = 0

    print("Network Equipment Inventory\n")
    print("\tequipment name\tIP address")
    for router, IPA in routers.items():
        print('\t'+ router + '\t\t' + IPA)
    for switch, IPA in switches.items():
        print('\t'+ switch + '\t\t' + IPA)

    #get valid device and ip address, then update dictionary
    device = getValidDevice(routers, switches)
    while device != "x":
        ipAddress, invalidIPCount = getValidIP(invalidIPCount, invalidIPAddresses)
        if device in routers:
            routers[device] = ipAddress
        else:
            switches[device] = ipAddress
        updated[device] = ipAddress
        devicesUpdatedCount += 1
        print(device, "was updated; the new IP address is", ipAddress)
        device = getValidDevice(routers, switches)

    print("\nSummary:\n")
    print("Number of devices updated:", devicesUpdatedCount)

    ##---->>>> write the updated dictionary to a file using json.dump
    try:
        with open(UPDATED_FILE, 'w', encoding='utf-8') as f:
            json.dump(updated, f)
    except OSError as e:
        print(f"Could not write {UPDATED_FILE}: {e}")

    print("\nNumber of invalid addresses attempted:", invalidIPCount)

    ##---->>>> write the list of invalid addresses to a file
    try:
        with open(INVALID_FILE, 'w', encoding='utf-8') as f:
            json.dump(invalidIPAddresses, f)
    except OSError as e:
        print(f"Could not write {INVALID_FILE}: {e}")

#top-level scope check
if __name__ == "__main__":
    main()
