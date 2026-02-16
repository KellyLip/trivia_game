# PROTOCOL CONSTANTS

DATA_DELIMITER = "#"
CMD_FIELD_LENGTH = 16
LENGTH_FIELD_LENGTH = 4
MAX_DATA_LENGTH = 10**LENGTH_FIELD_LENGTH-1
ERROR_RETURN = None
DELIMITER = "|"
MSG_HEADER_LENGTH = CMD_FIELD_LENGTH + 1 + LENGTH_FIELD_LENGTH

PROTOCOL_CLIENT = {
    "login_msg": "LOGIN",
    "logout_msg": "LOGOUT",
    "get_question_msg": "GET_QUESTION",
    "send_answer_msg": "SEND_ANSWER",
    "my_score_msg": "MY_SCORE",
    "highscore_msg": "HIGHSCORE",
    "logged_msg": "LOGGED"
}

PROTOCOL_SERVER = {
    "login_ok_msg": "LOGIN_OK",
    "login_failed_msg": "ERROR",
    "your_question_msg": "YOUR_QUESTION",
    "correct_answer_msg": "CORRECT_ANSWER",
    "wrong_answer_msg": "WRONG_ANSWER",
    "your_score_msg": "YOUR_SCORE",
    "all_score_msg": "ALL_SCORE",
    "error_msg": "ERROR",
    "no_questions_msg": "NO_QUESTIONS",
    "logged_answer_msg": "LOGGED_ANSWER"
}

# FUNCTIONS

def split_data(msg, expected_fields):
    """
    Helper method. Gets a string and number of expected fields in it. 
    Splits the string using protocol's data field delimiter (|#) and 
    validates that there are correct number of fields.
    Returns: list of fields if all ok. If some error occured, returns [None]
    """
 	# Count how many # symbols appear
    count = msg.count(DATA_DELIMITER)
	# Check if count match what we expect
    if count == expected_fields:
        return msg.split(DATA_DELIMITER)
    else:
        return [None]
    

def join_data(msg_fields):
    """
    Helper method. Gets a list, joins all of it's fields to one string divided by the data delimiter. 
    Returns: string that looks like cell1#cell2#cell3
    """
    # convert everything into a string (for .join() function)
    string_list = [str(item) for item in msg_fields]
    # join them using #
    return DATA_DELIMITER.join(string_list)

def build_message(cmd, data):
    """
    Gets command name (str) and data field (str) and creates a valid protocol message
    Returns: str, or None if error occured
    """
    # Check for illegal sizes
    if len(cmd) > CMD_FIELD_LENGTH or len(data) > MAX_DATA_LENGTH:
        return ERROR_RETURN
    # Format the command
    padded_cmd =  cmd.ljust(CMD_FIELD_LENGTH)
    # Format the length
    data_length_str = str(len(data)).zfill(LENGTH_FIELD_LENGTH)
    # Glue everything together
    full_msg = f"{padded_cmd}{DELIMITER}{data_length_str}{DELIMITER}{data}"

    return full_msg

def parse_message(data):
    """
    Parses protocol message and returns command name and data field
    Returns: cmd (str), data (str). If some error occured, returns None, None
    """
    # Check for illegal sizes
    if len(data) < MSG_HEADER_LENGTH: #22
        return None, None
    # Cut form 0 to 16
    cmd_part = data[:CMD_FIELD_LENGTH]
    # Extract the delimiters
    delimiter1 = data[CMD_FIELD_LENGTH]
    delimiter2 = data[MSG_HEADER_LENGTH]
    # Check if delimiters are correct
    if delimiter1 != DELIMITER or delimiter2 != DELIMITER:
        return None, None
    # Extract the length - cut from 17 to 21
    len_part = data[CMD_FIELD_LENGTH + 1 : MSG_HEADER_LENGTH]

    try:
        msg_len = int(len_part)
    except ValueError:
        return None, None

    # Cut from 22 to the end
    msg_content = data[MSG_HEADER_LENGTH + 1 : ]

    # Validate data length
    if len(msg_content) != msg_len:
        return None, None
    
    return cmd_part.strip(), msg_content

# TESTING

#if __name__ == "__main__":

# testing split_data

#     print(split_data("username#password", 1))
#     print(split_data("user#name#pass#word", 2))
#     print(split_data("username", 2))
#     print(split_data("JustOneWord", 0))

# testing join_data

#     list1 = ["username", "password"]
#     print(join_data(list1))
#     list2 = ["score", 100, 4.5]
#     print(join_data(list2))

# testin build_message

#     print(build_message("LOGIN", "aaaa#bbbb"))
#     print(build_message("LOGOUT", ""))
#     print(build_message("THIS_COMMAND_IS_WAY_TOO_LONG", ""))

# testing parse_message

#     valid_msg = "LOGIN           |0009|user#pass"
#     print(parse_message(valid_msg))
#     broken_msg = "LOGIN            0009|user#pass"
#     print(parse_message(broken_msg))
#     lazy_msg = "LOGIN           |   9|user#pass"
#     print(parse_message(lazy_msg))
#     lying_msg = "LOGIN           |0005|user#pass"
#     print(parse_message(lying_msg))