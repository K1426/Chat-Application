#-------------------------------------------------------------------------------
#   libraries
#-------------------------------------------------------------------------------
import socket
import pickle
from threading import Thread

#-------------------------------------------------------------------------------
#   initializing ip, socket, storage arrays etc
#-------------------------------------------------------------------------------
server_host = "0.0.0.0"
server_port = 5002
separator = "<sep>"

#   sockets
client_sockets = []

#   names with sockets
session_info = []

#   names iwth passwords
user_info = []

try:
    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((server_host, server_port))
    server_socket.listen(5)
    print(f"[*] Listening as {server_host}:{server_port}")
except Exception as e:
    print(f"[!] Error: {e}")
    quit()

#-------------------------------------------------------------------------------
#   loading pre existing user data
#-------------------------------------------------------------------------------
def loadInfo():
    try:
        storage = open("users.txt", "rb")
        content = pickle.load(storage)
    except FileNotFoundError as e:
        print("Initializing data...")
        content = []
    except Exception as e:
        print(f"[!] Error: {e}")
        content = []
    return content

#-------------------------------------------------------------------------------
#   saving user data to file
#-------------------------------------------------------------------------------
def saveInfo(content, filename):
    storage = open(filename, "wb")
    pickle.dump(content, storage)
    storage.close()

#-------------------------------------------------------------------------------
#   returning an array of names
#   of recipients in unicasting
#-------------------------------------------------------------------------------
def recipients(message):
    words = message.split(" ")
    rec_names = []
    for w in words:
        if "@" in w and any(w[1:] == info[0] for info in session_info):
            rec_names.append(w[1:])
    return rec_names

#-------------------------------------------------------------------------------
#   listening for users
#-------------------------------------------------------------------------------
def listenForClient(arg_socket):
    while True:
        
        try:
            msg = arg_socket.recv(1024).decode()
        
        #   if the user has disconnected
        except ConnectionResetError as e:
            print(f"[-] {arg_socket.getpeername()} disconnected")
            ind = client_sockets.index(arg_socket)
            client_sockets.remove(arg_socket)
            if len(session_info) > ind:
                name = session_info[ind][0]
                session_info.pop(ind)
                sendToAll(name + " has left the chat")
            break
        #   any other exception
        except Exception as e:
            print(e)
            quit()
        
        #   if message is received
        else:

            try:

                #   registration
                if ":::" in msg:
                    name = msg[3:]

                    if any(name == info[0] for info in user_info):
                        arg_socket.send(("::err::duplicate::").encode())
                        continue
                    else:
                        arg_socket.send(("::success::").encode())
                        pw = arg_socket.recv(1024).decode()
                        session_info.append([name, arg_socket])
                        user_info.append([name, pw])
                        saveInfo(user_info, "users.txt")
                        arg_socket.send(("::success::").encode())
                        sendToAll(name + " has joined us!")
                
                #   login
                elif "::" in msg:
                    cred = msg.split("::")
                    if cred in user_info:
                        arg_socket.send(("::success::").encode())
                        session_info.append([cred[0], arg_socket])
                        sendToAll(cred[0] + " has returned!")
                    else:
                        arg_socket.send(("::err::invalid::").encode())
                
                #   actual messages
                elif separator in msg:
                    msg = msg.replace(separator, ": ", 1)
                    #   unicasting
                    if "@" in msg:
                        sender = msg[msg.find("] ") + 2:]
                        sender = sender[:sender.find(":")]
                        rec_names = recipients(msg)
                        if len(rec_names) == 0:
                            arg_socket.send(("::err::usersnotfound::").encode())
                            continue
                        if sender not in rec_names:
                            rec_names.append(sender)
                        sendToSome("[DM] " + msg, rec_names)
                    #   broadcasting
                    else:
                        sendToAll(msg)
                
                #   erroneous messages
                else:
                    arg_socket.send(("::err::notunderstood::").encode())
            
            #   if user disconnects in the middle of these things
            except ConnectionResetError as e:
                print(f"[-] {arg_socket.getpeername()} disconnected")
                ind = client_sockets.index(arg_socket)
                client_sockets.remove(arg_socket)
                if len(session_info) > ind:
                    name = session_info[ind][0]
                    session_info.pop(ind)
                    sendToAll(name + " has left the chat")
                break

#-------------------------------------------------------------------------------
#   unicasting
#   note: when sending a message
#   to someone who
#   is not logged in
#   the message appears
#   only in sender window
#   when sending it to someone
#   who does not exist
#   it is sent to everyone
#-------------------------------------------------------------------------------
def sendToSome(ann, rec):
    for info in session_info:
        if info[0] in rec:
            info[1].send(ann.encode())

#-------------------------------------------------------------------------------
#   broadcasting
#-------------------------------------------------------------------------------
def sendToAll(ann):
    for client_socket in client_sockets:
        client_socket.send(ann.encode())

#-------------------------------------------------------------------------------
#   load information, start listening thread
#-------------------------------------------------------------------------------
try:
    user_info = loadInfo()

    while True:
        client_socket, client_address = server_socket.accept()
        print(f"[+] {client_address} connected")
        client_sockets.append(client_socket)
        listen_thread = Thread(target=listenForClient, args=(client_socket,))
        listen_thread.daemon = True
        listen_thread.start()

except Exception as e:
    print(f"[!] Error: {e}")
    quit()


for cs in client_sockets:
    cs.close()

server_socket.close()
#-------------------------------------------------------------------------------