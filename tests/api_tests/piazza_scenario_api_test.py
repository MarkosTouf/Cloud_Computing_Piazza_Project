

from fastapi.testclient import TestClient
import jwt
from security import SECRET_KEY, ALGORITHM
from datetime import datetime, timezone, timedelta
import pytest

#Scenario API tests


users_dictionary ={"Olga":{"user_name": "Olga", "email": "olga@example.com", "password": "secretolga123"},
                   "Nick":{"user_name": "Nick", "email": "nick@example.com", "password": "secretnick456"},
                   "Mary":{"user_name": "Mary", "email": "mary@example.com", "password": "secretmary789"},
                   "Nestor":{"user_name": "Nestor", "email": "nestor@example.com", "password": "secretnestor012"}}

olga_expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=10)
olga_past_expiry_timestamp = datetime.now(timezone.utc) - timedelta(minutes=10)
nick_expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=15)
mary_expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=20)

Post_data = {"Olga valid tech post":{"title": "Olga tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{olga_expiry_timestamp}"},\
            "Olga past expiry attempt":{"title": "Olga tech post other", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{olga_past_expiry_timestamp}"},\
            "Nick valid tech post":{"title": "Nick tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{nick_expiry_timestamp}"},\
            "Mary valid tech post":{"title": "Mary tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{mary_expiry_timestamp}"} }



def register_users(client, users):

    users_status_codes = {}
    users_response_bodies = {}


    for user in users:
        user_data = users_dictionary[user]

        registered = client.post("/auth/register", json=user_data)
        registration_status_code = registered.status_code
        users_status_codes[user] = registration_status_code

        registration_response_body = registered.json()
        registration_response_attributes = registration_response_body
        users_response_bodies[user]= registration_response_attributes

    return (users_status_codes, users_response_bodies)

def login_users(client, users):    
    access_tokens={}
    payloads_users = {}
    logins_users = {}

    for user in users:
        user_data = users_dictionary[user]
        login = client.post("/auth/login", json=user_data)
        access_token = login.json()["access_token"]
        access_tokens[user]=access_token
        payload = jwt.decode(access_token,SECRET_KEY,algorithms=[ALGORITHM])
        payloads_users[user] = payload
        logins_users[user] = login

    return (logins_users, access_tokens, payloads_users)



# TC01	Olga, Nick, Mary and Nestor register successfully

def test_TC01_registration(client: TestClient):

    users = ["Olga", "Nick", "Mary", "Nestor"]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)

    for user in users:
        assert users_reg_status_codes[user] == 201  # Check successful registration status code
        assert set(users_reg_reposnse_bodies[user]) == {"user_id", "user_name", "email"}  #check response attributes


def test_TC02_login_and_tokens(client: TestClient):
    users = ["Olga", "Nick", "Mary", "Nestor"]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)
    (logins_users, access_tokens, payloads_users) = login_users(client,users)

    for user in users:
        user_data = users_dictionary[user]
        login = logins_users[user]
        payload = payloads_users[user]

        assert login.status_code == 200 # check successful login
        assert payload["sub"] == user_data["email"] # check token has correct user
        assert payload["exp"] is not None # check token has expiration



def test_TC03_Olga_missing_token(client: TestClient):

    users = ["Olga"]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)       
    (logins_users, access_tokens, payloads_users) = login_users(client,users)

    get_posts_missing_token_response = client.get("/posts", headers={}) # HTTP headers has no "authorization" key value pair, so no token. Token missing.
    assert get_posts_missing_token_response.status_code == 401
    assert get_posts_missing_token_response.json()["detail"] == "Not Authenticated"

# ** for double_registration test
# double_register_attempt = client.post("/auth/register", json=olga_user_data)
# assert double_register_attempt.status_code == 409 # Check double registration gets 409 status code

@pytest.mark.parametrize("user, post_to_send, exp_status_code,exp_post_attributes,exp_author_id,exp_title,exp_content,exp_timestamp_expiry", \
                         [('Olga', "Olga valid tech post", 201, \
                        {"post_id", "author_id", "title", "content", "creation_timestamp", "expiry_timestamp", "status", "like_count", "dislike_count"}, \
                        1, "Olga tech post", "This is my post.", olga_expiry_timestamp.replace(tzinfo=None).isoformat()),

                        ('Nick',"Nick valid tech post", 201, \
                        {"post_id", "author_id", "title", "content", "creation_timestamp", "expiry_timestamp", "status", "like_count", "dislike_count"}, \
                        1, "Nick tech post", "This is my post.", nick_expiry_timestamp.replace(tzinfo=None).isoformat()),

                        ('Mary',"Mary valid tech post", 201, \
                        {"post_id", "author_id", "title", "content", "creation_timestamp", "expiry_timestamp", "status", "like_count", "dislike_count"}, \
                        1, "Mary tech post", "This is my post.", mary_expiry_timestamp.replace(tzinfo=None).isoformat())],
                        ids=["TC04", "TC05", "TC06"]
                        )

def test_tech_post_expiry_timestamp(client:TestClient, user, post_to_send, exp_status_code,exp_post_attributes,exp_author_id,exp_title,exp_content,exp_timestamp_expiry):

    users = [user]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)       
    (logins_users, access_tokens, payloads_users) = login_users(client,users)

    create_valid_post = client.post("/posts", headers={"Authorization": f"Bearer {access_tokens[user]}"} , json=Post_data.get(post_to_send))
    print(create_valid_post.json())
    assert create_valid_post.status_code == exp_status_code # Succesful Olga Tech Post create request.

    assert set(create_valid_post.json()) == exp_post_attributes

    assert create_valid_post.json()["author_id"] == exp_author_id
    assert create_valid_post.json()["title"] == exp_title
    assert create_valid_post.json()["content"] == exp_content
    assert create_valid_post.json()["expiry_timestamp"] == exp_timestamp_expiry

# PostCreate_Response(
#     *,
#     post_id: int,
#     author_id: int,
#     title: str,
#     content: str,
#     creation_timestamp: datetime,
#     expiry_timestamp: datetime,
#     status: Valid_Status,
#     like_count: int,
#     dislike_count: int
# )


# create_past_expiry_post = client.post("/posts",  headers={"Authorization": f"Bearer {access_token}"}, json=Post_data.get("Olga past expiry attempt"))
# assert create_past_expiry_post.status_code == 422 # Olga attempted to create post past its expiry detail in request.
# assert create_past_expiry_post.json()["detail"] == "Cannot create post with past expiry time."


# def test_TC05_Nick_tech_post_expiry_timestamp(client:TestClient):

#     nick_valid_tech_post = client.post("/posts", json=Post_data.get("Nick valid tech post"))
#     assert nick_valid_tech_post.status_code == 201 

# def test_TC06_Mary_tech_post_expiry_timestamp(client:TestClient):

#     mary_valid_tech_post = client.post("/posts", json=Post_data.get("Mary valid tech post"))
#     assert mary_valid_tech_post.status_code == 201


















