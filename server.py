import socket
import chatlib

# GLOBALS
users = {}
questions = {}
logged_users = {} # a dictionary of client hostnames to usernames - will be used later

ERROR_MSG = "Error! "
SERVER_PORT = 5678
SERVER_IP = "127.0.0.1"

# Data Loaders #

def load_questions():
	"""
	Loads questions bank from file	## FILE SUPPORT TO BE ADDED LATER
	Recieves: -
	Returns: questions dictionary
	"""
	questions = {
				2313 : {"question":"How much is 2+2","answers":["3","4","2","1"],"correct":2},
				4122 : {"question":"What is the capital of France?","answers":["Lion","Marseille","Paris","Montpellier"],"correct":3} 
				}
	
	return questions

def load_user_database():
	"""
	Loads users list from file	## FILE SUPPORT TO BE ADDED LATER
	Recieves: -
	Returns: user dictionary
	"""
	users = {
			"test"		:	{"password":"test","score":0,"questions_asked":[]},
			"yossi"		:	{"password":"123","score":50,"questions_asked":[]},
			"master"	:	{"password":"master","score":200,"questions_asked":[]}
			}
	return users


# HELPER SOCKET METHODS

def build_and_send_message(conn, code, msg):
	""" 
	Builds a new message using chatlib, wanted code and message.
	Prints debug info, then sends it to the given socket.
	"""
	full_msg = chatlib.build_message(code, msg)
	print("[SERVER] ", full_msg)
	conn.send(full_msg.encode())


def recv_message_and_parse(conn):
    """
    Receives a new message from given socket, then parses the message using chatlib.
    Returns: cmd (str) and data (str) of the received message. 
    """
    try:
        full_msg_bytes = conn.recv(1024)
        if not full_msg_bytes:
            return None, None
            
        full_msg = full_msg_bytes.decode()
        
        print(f"[CLIENT] Received: {full_msg}")
        
        cmd, data = chatlib.parse_message(full_msg)
        
        return cmd, data
    except Exception as e:
        print(f"[SERVER] Error receiving message: {e}")
        return None, None
    

# SOCKET CREATOR

def setup_socket():
    """
    Creates new listening socket and returns it
    Recieves: -
    Returns: the socket object
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    sock.bind((SERVER_IP, SERVER_PORT))

    sock.listen()
    
    print(f"Server is listening on {SERVER_IP}:{SERVER_PORT}...")
    return sock

def send_error(conn, error_msg):
    """
    Send error message with given message
    Recieves: socket, message error string from called function
    Returns: None
    """
    build_and_send_message(conn, chatlib.PROTOCOL_SERVER["error_msg"], error_msg)

##### MESSAGE HANDLING

def handle_login_message(conn, data):
     """
    Gets socket and message data of login message. Checks user and pass exists and match.
    If not - sends error and finished. If all ok, sends OK message and adds user and address to logged_users
    Recieves: socket, message code and data
    Returns: None (sends answer to client)
    """
     global users
     global logged_users

     credentials = chatlib.split_data(data, 1)

     if credentials == [None]:
          send_error(conn, "User does not exist")
          return
     
     username = credentials[0]
     password = credentials[1]

     if username not in users:
          send_error(conn, "User does not exist")
          return
     
     if users[username]["password"] != password:
          send_error(conn, "Incorrect password")
          return
     
     logged_users[conn.getpeername()] = username
     build_and_send_message(conn, chatlib.PROTOCOL_SERVER["login_ok_msg"], "")
     print(f"[SERVER] User '{username}' logged in successfully.")


def handle_logout_message(conn, address):
     """
    Closes the given socket and removes the user from logged_users dictionary.
    Receives: socket, address
    Returns: None
    """
     global logged_users

     if address in logged_users:
          username = logged_users[address]
          del logged_users[address]
          print(f"[SERVER] User '{username}' has logged out.")
     else:
          print(f"[SERVER] Unknown connection at '{address}' is closing.")

     # Wrap in try/except in case the socket is already forcibly closed
     try:
         conn.close()
     except Exception:
         pass


def handle_client_message(conn, cmd, data):
    global logged_users
    address = conn.getpeername()
    
    # Pre-authentication check
    if address not in logged_users:
        if cmd == chatlib.PROTOCOL_CLIENT["login_msg"]:
            handle_login_message(conn, data)
        else:
            send_error(conn, "Please login first")
        return

    username = logged_users[address]

    # Game logic routing
    if cmd == chatlib.PROTOCOL_CLIENT["logout_msg"]:
        handle_logout_message(conn, address) # <-- CHANGED: Passed address here
    elif cmd == chatlib.PROTOCOL_CLIENT["my_score_msg"]:
        handle_getscore_message(conn, username)
    elif cmd == chatlib.PROTOCOL_CLIENT["highscore_msg"]:
        handle_highscore_message(conn)
    elif cmd == chatlib.PROTOCOL_CLIENT["logged_msg"]:
        handle_logged_message(conn)
    elif cmd == chatlib.PROTOCOL_CLIENT["get_question_msg"]:
        handle_question_message(conn)
    elif cmd == chatlib.PROTOCOL_CLIENT["send_answer_msg"]:
        handle_answer_message(conn, username, data)
    else:
        send_error(conn, "Unknown command")

def handle_getscore_message(conn, username):
    """
    Sends the user's current score to the client.
    """
    global users
    # Fetch score from the users dictionary
    score = users[username]["score"]
    # Send using the server protocol constant for score
    build_and_send_message(conn, chatlib.PROTOCOL_SERVER["your_score_msg"], str(score))

def handle_highscore_message(conn):
    """
    Sends the high-score table to the client (sorted high to low).
    """
    global users
    # Sort users by score in descending order
    # Each item is (username, user_data_dict)
    sorted_list = sorted(users.items(), key=lambda x: x[1]['score'], reverse=True)
    
    # Build the string: "Name: Score\nName: Score..."
    highscore_lines = []
    for username, data in sorted_list:
        highscore_lines.append(f"{username}: {data['score']}")
    
    highscore_table = "\n".join(highscore_lines)
    build_and_send_message(conn, chatlib.PROTOCOL_SERVER["all_score_msg"], highscore_table)

def handle_logged_message(conn):
    """
    Sends a list of currently logged-in usernames to the client.
    """
    global logged_users
    # Get all usernames from the dictionary values
    user_list = list(logged_users.values())
    # Join them with commas
    logged_str = ", ".join(user_list)
    build_and_send_message(conn, chatlib.PROTOCOL_SERVER["logged_answer_msg"], logged_str)


import random

def create_random_question():
    """
    Selects a random question from the bank and returns it formatted for the protocol.
    Returns: str (id#question#ans1#ans2#ans3#ans4)
    """
    global questions
    # Get a list of all question IDs
    question_ids = list(questions.keys())
    
    if not question_ids:
        return ""

    # Pick a random ID
    q_id = random.choice(question_ids)
    q_data = questions[q_id]
    
    # Format the answers using join_data helper
    answers_str = chatlib.join_data(q_data["answers"])
    
    # Final data string: ID#Question#Answers
    return f"{q_id}#{q_data['question']}#{answers_str}"


def handle_question_message(conn):
    """
    Generates a random question and sends it to the client.
    """
    question_str = create_random_question()
    
    if question_str == "":
        build_and_send_message(conn, chatlib.PROTOCOL_SERVER["no_questions_msg"], "")
    else:
        build_and_send_message(conn, chatlib.PROTOCOL_SERVER["your_question_msg"], question_str)

def handle_answer_message(conn, username, data):
    """
    Checks the user's answer, updates score, and sends feedback.
    """
    global users
    global questions

    # Split the answer data (expected format: "question_id#answer_index")
    parts = chatlib.split_data(data, 1)
    if parts == [None]:
        send_error(conn, "Invalid answer format")
        return

    q_id = int(parts[0]) # Convert string ID to integer
    user_choice = int(parts[1])

    # Check if the question exists
    if q_id not in questions:
        send_error(conn, "Question ID not found")
        return

    correct_choice = questions[q_id]["correct"]

    # Reverted to your original logic: direct comparison!
    if user_choice == correct_choice:
        # Update user score (+5 points)
        users[username]["score"] += 5
        build_and_send_message(conn, chatlib.PROTOCOL_SERVER["correct_answer_msg"], "")
    else:
        # Send wrong answer message with the exact correct index
        build_and_send_message(conn, chatlib.PROTOCOL_SERVER["wrong_answer_msg"], str(correct_choice))

        
def main():
    # 1. Initialize global data
    global users
    global questions
    users = load_user_database()
    questions = load_questions()
    
    print("Welcome to Trivia Server!")
    
    # 2. Setup the listening socket
    listen_sock = setup_socket()
    
    while True:
        # 3. Wait for a new client to connect
        print("\n[SERVER] Waiting for a new connection...")
        client_sock, client_address = listen_sock.accept()
        print(f"[SERVER] New connection from {client_address}")
        
        # 4. Handle messages from this specific client in a loop
        client_active = True
        while client_active:
            try:
                # 5. Receive and parse the message
                cmd, data = recv_message_and_parse(client_sock)
                
                # 6. Handle disconnection (Logout or sudden exit)
                if cmd is None:
                    print(f"[SERVER] Client {client_address} disconnected abruptly.")
                    handle_logout_message(client_sock, client_address) # <-- CHANGED
                    client_active = False
                
                elif cmd == chatlib.PROTOCOL_CLIENT["logout_msg"]:
                    handle_logout_message(client_sock, client_address) # <-- CHANGED
                    client_active = False
                
                # 7. Process valid commands
                else:
                    handle_client_message(client_sock, cmd, data)
            
            except Exception as e:
                print(f"[SERVER] Error handling client: {e}")
                handle_logout_message(client_sock, client_address) # <-- CHANGED
                client_active = False


if __name__ == "__main__":
    main()
