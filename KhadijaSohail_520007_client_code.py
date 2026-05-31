#-------------------------------------------------------------------------------
#   libraries
#-------------------------------------------------------------------------------
import socket
import os
from threading import Thread
from datetime import datetime

#-------------------------------------------------------------------------------
#   intializing ip, socket
#-------------------------------------------------------------------------------
server_host = "127.0.0.1"
server_port = 5002
separator = "<sep>"


try:
    mysocket = socket.socket()
    print(f"[*] Connecting to {server_host}:{server_port}...")
    mysocket.connect((server_host, server_port))
    print("[+] Connected")
except Exception as e:
    print(f"[!] Error: {e}")
    quit()

#-------------------------------------------------------------------------------
#   user inputs, checking for validity
#   and things they are allowed to do
#-------------------------------------------------------------------------------
def interact(prompt = "", mode = ""):
    user_input = input(prompt)
    if user_input.lower() == "/q":
        os.system("cls")
        quit()
    elif user_input == "":
        print("\033[A\033[K\033[A")
        user_input = interact(prompt, mode)
    elif "::" in user_input:
        print("\033[A\033[K\033[A[!] You cannot enter two or more consecutive colons (:).")
        user_input = interact(prompt, mode)
    elif mode == "reg/login" and " " in user_input:
        print("\033[A\033[K\033[A[!] Usernames cannot have spaces.")
        user_input = interact(prompt, mode)
    return user_input

#-------------------------------------------------------------------------------
#   login function
#-------------------------------------------------------------------------------
def login():
    name = interact("Enter name: ", "reg/login")
    pw = interact("Enter password: ")
    mysocket.send((name + "::" + pw).encode())
    msg = mysocket.recv(1024).decode()

    while msg == "::err::invalid::":
        print("\033[A\033[K\033[A\033[K\033[AInvalid credentials. Please try again")
        name = interact("Enter name: ", "reg/login")
        pw = interact("Enter password: ")
        mysocket.send((name + "::" + pw).encode())
        msg = mysocket.recv(1024).decode()
    print("Successfully logged in!")

    return name

#-------------------------------------------------------------------------------
#   registration
#-------------------------------------------------------------------------------
def register():
    name = interact("Enter a username: ", "reg/login")
    mysocket.send((":::" + name).encode())
    msg = mysocket.recv(1024).decode()

    while msg == "::err::duplicate::":
        print("That one's already taken :\\")
        name = interact("Enter a username: ", "reg/login")
        mysocket.send((":::" + name).encode())
        msg = mysocket.recv(1024).decode()
    
    print("Nice name!")
    pw = interact("Now enter a password for your new account: ")
    mysocket.send(pw.encode())
    msg = mysocket.recv(1024).decode()
    
    print("Successfully registered!")
    
    return name


#-------------------------------------------------------------------------------
#   listening for messages
#-------------------------------------------------------------------------------
def listenForServer():
    try:
        while True:
            msg = mysocket.recv(1024).decode()
            if msg == "::err::usersnotfound::":
                print("None of these users exist")
            else:
                print("\n" + msg)
    except Exception as e:
        print(f"[!] Error: {e}")
        mysocket.close()
        os._exit(1)


#-------------------------------------------------------------------------------
#   startup menu
#-------------------------------------------------------------------------------
def menu():
    choice = ""
    while choice != "1" and choice != "2":
        os.system("cls")
        print("----------------------------------------")
        print("|    Choose one of the following:      |")
        print("|    1. Register                       |")
        print("|    2. Login                          |")
        print("----------------------------------------")
        choice = interact("Choose 1 or 2: ")
        if choice == "1":
            name = register()
        elif choice == "2":
            name = login()

    return name

#-------------------------------------------------------------------------------
#   send a message
#-------------------------------------------------------------------------------
def sendMessage(name):
    to_send = interact()
    print("\033[A\033[K\033[A")
    date_now = datetime.now().strftime("%Y-%m-%d %H:%M")
    to_send = f"[{date_now}] {name}{separator}{to_send}"
    mysocket.send(to_send.encode())


#-------------------------------------------------------------------------------
#   main window, initialization,
#   start of listening thread
#-------------------------------------------------------------------------------
try:
    name = menu()

    os.system("cls")
    print("--------------------------------------------------")
    print("|    Instructions:                               |")
    print("|    1. The messages you send generally will     |")
    print("|       be sent to everyone                      |")
    print("|    2. To send direct/private messages,         |")
    print("|       message, use \"@username\"                 |")
    print("|    3. If an intended receiver is logged out    |")
    print("|       the message will not be sent to them     |")
    print("|    4. To quit, enter \"/q\"                      |")
    print("|    5. Press enter to continue                  |")
    print("--------------------------------------------------")

    x = input()
    os.system("cls")

    listen_thread = Thread(target=listenForServer)
    listen_thread.daemon = True
    listen_thread.start()

    while True:
        sendMessage(name)

except Exception as e:
    print(f"[!] Error: {e}")
    quit()

finally:
    mysocket.close()
#-------------------------------------------------------------------------------