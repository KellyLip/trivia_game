import socket
import chatlib  # To use chatlib functions or consts, use chatlib.****

SERVER_IP = "127.0.0.1"  # Our server will run on same computer as client
SERVER_PORT = 5678

def connect():
    """
    Creates a socket and connects it to the server.
    Returns: The connected socket object.
    """
    # Create the socket object
    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Connect to the server
    my_socket.connect((SERVER_IP, SERVER_PORT))
    # Return the socket so we can use it later to send/receive data
    return my_socket


def error_and_exit(error_msg):
    """
    Prints the error message and terminated the program.
    """
    # Print the error message
    print(error_msg)
    # Exit the program
    exit()


def recv_message_and_parse(conn):
    """
    Receives a new message from given socket,
    then parses the message using chatlib.
    Parameters: conn (socket object)
    Returns: cmd (str) and data (str) of the received message. 
    If error occurred, will return None, None
    """
    try:
        # Receive data from the socket (up to 1024 bytes)
        full_msg_bytes = conn.recv(1024)
        # Decode the bytes to a string
        full_msg = full_msg_bytes.decode()
        # Parse the message using the library you wrote
        cmd, data = chatlib.parse_message(full_msg)
        
        return cmd, data
    
    except:
        return None, None


def build_and_send_message(conn, code, data):
    """
    Builds a new message using chatlib, wanted code and message. 
    Prints debug info, then sends it to the given socket.
    Parameters: conn (socket object), code (str), data (str)
    Returns: Nothing
    """
    # Use chatlib to build the protocol string
    full_msg = chatlib.build_message(code, data)
    # Print debug info
    print(f"[CLIENT] Sending: {full_msg}")
    # Send the message
    conn.send(full_msg.encode())


def login(conn):
    """
    Performs the login process with the server.
    Runs in a loop until a successful login (LOGIN_OK) is received.
    """
    while True:
        # Get details from the user
        username = input("PLease enter username: \n")
        password = input("Please enter password: \n")
        # Build the data string (username#password)
        data = chatlib.join_data([username, password])
        # Send the LOGIN message
        build_and_send_message(conn, chatlib.PROTOCOL_CLIENT["login_msg"], data)
        # Recieve serve response
        cmd, msg = recv_message_and_parse(conn)
        # Check if the login was successful
        if cmd == chatlib.PROTOCOL_SERVER["login_ok_msg"]:
            print("Logged in successfully!")
            return
        
        else:
            print("Login failed. Server said: " + msg)


def logout(conn):
    """
    Sends a logout message to the server.
    """
    build_and_send_message(conn, chatlib.PROTOCOL_CLIENT["logout_msg"], "")
    print("Logged out successfully.")


def build_send_recv_parse(conn, cmd, data):
    """
    Helper method to build, send, receive and parse a message.
    """
    build_and_send_message(conn, cmd, data)
    msg_code, msg_data = recv_message_and_parse(conn)
    return msg_code, msg_data


def get_score(conn):
    """
    Asks the server for the current user's score and prints it.
    """
    # Send request and get response
    cmd, data = build_send_recv_parse(conn, chatlib.PROTOCOL_CLIENT["my_score_msg"], "")
    # Check if the server replied with the correct command
    if cmd == chatlib.PROTOCOL_SERVER["your_score_msg"]:
        print(f"Your score is: {data}")
    else:
        print(f"Error retrieving score. Serve said: {data}")


def get_highscore(conn):
    """ 
    Asks the server for the high-score table and prints it.
    """
    cmd, data = build_send_recv_parse(conn, chatlib.PROTOCOL_CLIENT["highscore_msg"], "")

    if cmd == chatlib.PROTOCOL_SERVER["all_score_msg"]:
        print("High scores: \n" + data)
    else:
        print(f"Error retrieving high scores. Server said: {data}")


def play_question(conn):
    """
    Handles the flow of a single trivia question:
    1. Asks server for a question.
    2. Displays question and answers.
    3. Sends user's choice.
    4. Displays result (Correct/Wrong)
    """
    # Ask server for a question
    cmd, data = build_send_recv_parse(conn, chatlib.PROTOCOL_CLIENT["get_question_msg"], "")

    # Handle "No more questions" case
    if cmd == chatlib.PROTOCOL_SERVER["no_questions_msg"]:
        print("Game over! No more questions available.")
        return
    
    # Handle valid question
    if cmd == chatlib.PROTOCOL_SERVER["your_question_msg"]:
        fields = data.split("#")

        if len(fields) < 6:
            print("Error: Invalid question format received.")
            return
    
        question_id = fields[0]
        question_text = fields[1]
        answers = fields[2:]

        # Display the question
        print(f"\nQ: {question_text}")
        for index, ans in enumerate(answers):
            print(f"\t{index + 1}. {ans}")

        # Get answer from the user
        choice = input("Please choose an answer [1-4]: ")    

        # Build the answer packet
        answer_data = chatlib.join_data([question_id, choice])

        # Send answer and wait for result
        cmd, data = build_send_recv_parse(conn, chatlib.PROTOCOL_CLIENT["send_answer_msg"], answer_data)

        if cmd == chatlib.PROTOCOL_SERVER["correct_answer_msg"]:
            print("YES!!! Correct answer!")
        elif cmd == chatlib.PROTOCOL_SERVER["wrong_answer_msg"]:
            print(f"Wrong! Correct answer is: {data}")
        else:
            print(f"Error: {data}")

    else:
        print(f"Error getting question: {data}")


def get_logged_users(conn):
    """ 
    Asks server for a list of logged-in users and prints them
    """
    cmd, data = build_send_recv_parse(conn, chatlib.PROTOCOL_CLIENT["logged_msg"], "")

    if cmd == chatlib.PROTOCOL_SERVER["logged_answer_msg"]:
        print("Logged users: " + data)
    else:
        print(f"Error retrieving users: {data}")


def main():
    # Connect to the server
    my_socket = connect()
    # Login
    login(my_socket)
    # --- Game logic goes here ---
    while True:
        print("\n-------------------")
        print("p    Play Trivia")
        print("s    Get my score")
        print("h    Get high score")
        print("l    Get logged users")
        print("q    Quit")
        choice = input("Please enter your choice: ")

        if choice == "s":
            get_score(my_socket)
        elif choice == "h":
            get_highscore(my_socket)
        elif choice == "l":
            get_logged_users(my_socket)
        elif choice == "q":
            break
        elif choice == "p":
            play_question(my_socket)
        else:
            print("Invalid choice, please try again")
    # Logout
    logout(my_socket)
    # Close the physical connection
    my_socket.close()


if __name__ == '__main__':
    main()
