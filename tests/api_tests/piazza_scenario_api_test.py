

from fastapi.testclient import TestClient
import jwt
from security import SECRET_KEY, ALGORITHM
from datetime import datetime, timezone, timedelta

#Scenario API tests


users_dictionary ={"Olga":{"user_name": "Olga", "email": "olga@example.com", "password": "secretolga123"}}

expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=10)
past_expiry_timestamp = datetime.now(timezone.utc) - timedelta(minutes=10)
nick_expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=15)
mary_expiry_timestamp = datetime.now(timezone.utc) + timedelta(minutes=20)

Post_data = {"Olga valid tech post":{"title": "Olga tech post", "body": "This is my post." , "topics":["tech"], "expires_at": expiry_timestamp},\
            "Olga past expiry attempt":{"title": "Olga tech post other", "body": "This is my post." , "topics":["tech"], "expires_at": past_expiry_timestamp},\
            "Nick valid tech post":{"title": "Nick tech post", "body": "This is my post." , "topics":["tech"], "expires_at": nick_expiry_timestamp},\
            "Mary valid tech post":{"title": "Mary tech post", "body": "This is my post." , "topics":["tech"], "expires_at": mary_expiry_timestamp}    }


# TC01	Olga, Nick, Mary and Nestor register successfully



def test_registration(client: TestClient):
    user_data = users_dictionary.get("Olga")

    registered = client.post("/auth/register", json=user_data)

    registration_status_code = registered.status_code
    assert registration_status_code == 201  # Check successful registration status code

    registration_response = registered.json()
    registration_response_attributes = set(registration_response)
    assert registration_response_attributes == {"user_id", "user_name", "email"}  #check response attributes

    double_register_attempt = client.post("/auth/register", json=user_data)
    assert double_register_attempt.status_code == 409 # Check double registration gets 409 status code

    login = client.post("/auth/login", json=user_data)
    assert login.status_code == 200 # check successful login

    token = login.json()["access_token"]

    payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM]  )

    assert payload["sub"] == user_data["email"] # check token has correct user
    assert payload["exp"] is not None # check token has expiration

    # user = client.
    # ( headers={"Authorization": f"Bearer {token}"})

    # without_token = login.json().pop("access_token")

    missing_token = None

    get_posts_response = client.get("/posts", headers={}) # HTTP headers has no "authorization" key value pair, so no token. Token missing.

    assert get_posts_response.status_code == 401
    assert get_posts_response.json()["detail"] == "Not Authenticated"

    create_valid_post = client.post("/posts", json=Post_data.get("Olga valid tech post"))
    assert create_valid_post.status_code == 201 # Succesful Olga Tech Post create request.

    create_past_expiry_post = client.post("/posts", json=Post_data.get("Olga past expiry attempt"))
    assert create_past_expiry_post.status_code == 422 # Olga attempted to create post past its expiry detail in request.
    assert create_past_expiry_post.json()["detail"] == "Cannot create post with past expiry time."
   
    nick_valid_tech_post = client.post("/posts", json=Post_data.get("Nick valid tech post"))
    assert nick_valid_tech_post.status_code == 201 

    mary_valid_tech_post = client.post("/posts", json=Post_data.get("Mary valid tech post"))
    assert mary_valid_tech_post.status_code == 201



















