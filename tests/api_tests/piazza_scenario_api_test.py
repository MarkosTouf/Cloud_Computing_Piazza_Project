

from typing import Literal

from fastapi.testclient import TestClient
import jwt
from security import SECRET_KEY, ALGORITHM
from datetime import datetime, timezone, timedelta
import pytest
from test_time import test_clock_initialisation

#Scenario API tests

# Users:
users_dictionary ={"Olga":{"user_name": "Olga", "email": "olga@example.com", "password": "secretolga123"},
                   "Nick":{"user_name": "Nick", "email": "nick@example.com", "password": "secretnick456"},
                   "Mary":{"user_name": "Mary", "email": "mary@example.com", "password": "secretmary789"},
                   "Nestor":{"user_name": "Nestor", "email": "nestor@example.com", "password": "secretnestor012"}}

# Post Expiries:
nestor_health_post_expiry = test_clock_initialisation + timedelta(minutes=5) # 1st Dec 10am 5minutes ( 5 minutes after the initiation of pytest fixture clock)
olga_expiry_timestamp = test_clock_initialisation + timedelta(minutes=10)
olga_past_expiry_timestamp = test_clock_initialisation - timedelta(minutes=10)
nick_expiry_timestamp = test_clock_initialisation + timedelta(minutes=15)
mary_expiry_timestamp = test_clock_initialisation + timedelta(minutes=20)

# Post Types and Posts:
Post_data = {"Olga valid tech post":{"author": "Olga", "title": "Olga tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{olga_expiry_timestamp}"},\
            "Olga past expiry attempt":{"author": "Olga", "title": "Olga tech post other", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{olga_past_expiry_timestamp}"},\
            "Nick valid tech post":{"author": "Nick", "title": "Nick tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{nick_expiry_timestamp}"},\
            "Mary valid tech post":{"author": "Mary", "title": "Mary tech post", "body": "This is my post." , "topics":["Tech"], "expires_at": f"{mary_expiry_timestamp}"},
            "Nestor valid health post":{"author": "Nestor", "title": "Nestor health post", "body": "This is my health post." , "topics":["Health"], "expires_at": f"{nestor_health_post_expiry}"} }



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


def user_post(client, access_tokens, posts_to_send):

    created_posts={}

    for user in posts_to_send:

        created_valid_post = client.post("/posts", headers={"Authorization": f"Bearer {access_tokens[user]}"} , json=Post_data[posts_to_send[user]])
        
        print(created_valid_post.json()) # For exploring output during Test debugging.

        created_posts[user] = created_valid_post

    return created_posts


def user_react(client, access_tokens, users_posted, users_react):

    for usr_react in users_react:
        for usr in users_react[usr_react]:

            usr_post_id = users_posted[usr].json()["post_id"]

            users_reactions = client.put(f"/posts/{usr_post_id}/reaction", headers={"Authorization": f"Bearer {access_tokens[usr_react]}"}, json={"value":users_react[usr_react][usr]["value"]})
            
            assert users_reactions.status_code == 200
            assert users_reactions.json()["like_count"]== users_react[usr_react][usr]["like_count"]
            assert users_reactions.json()["dislike_count"]== users_react[usr_react][usr]["dislike_count"]


def setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions):    

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users_register_login) # registration
    (logins_users, access_tokens, payloads_users) = login_users(client,users_register_login) #logins

    users_posted = user_post(client, access_tokens, posts_to_send) # User posts - Nick, Mary posts

    users_reacted = user_react(client, access_tokens, users_posted, users_reactions) # User reactions

    return access_tokens, users_posted

def user_comment(client, access_tokens, users_posted, users_comment):

    for usr in users_comment:

        post_comments = users_comment[usr]

        for post_usr in post_comments:

            post_id = users_posted[post_usr].json()["post_id"]

            for comment in post_comments[post_usr]:

                comment_response = client.post(f"/posts/{post_id}/comments", headers={"Authorization": f"Bearer {access_tokens[usr]}"}, json={"body":comment})

                assert comment_response.status_code == 201
                assert comment_response.json()["content"] == comment



############ Tests ################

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

# Tests TC04, TC05, TC06 - Create Tech Posts with Expiry Timestamp - 
def test_tech_post_expiry_timestamp(client:TestClient, user: Literal['Olga'] | Literal['Nick'] | Literal['Mary'], post_to_send: Literal['Olga valid tech post'] | Literal['Nick valid tech post'] | Literal['Mary valid tech post'], exp_status_code: Literal[201],exp_post_attributes: set[str],exp_author_id: Literal[1],exp_title: Literal['Olga tech post'] | Literal['Nick tech post'] | Literal['Mary tech post'],exp_content: Literal['This is my post.'],exp_timestamp_expiry: str):

    users = [user]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)       
    (logins_users, access_tokens, payloads_users) = login_users(client,users)

    create_valid_post = client.post("/posts", headers={"Authorization": f"Bearer {access_tokens[user]}"} , json=Post_data.get(post_to_send))
    
    print(create_valid_post.json()) # For exploring output during Test debugging.

    assert create_valid_post.status_code == exp_status_code # Succesful Olga Tech Post create request.
    assert set(create_valid_post.json()) == exp_post_attributes

    assert create_valid_post.json()["author_id"] == exp_author_id
    assert create_valid_post.json()["title"] == exp_title
    assert create_valid_post.json()["content"] == exp_content
    assert create_valid_post.json()["expiry_timestamp"] == exp_timestamp_expiry

# create_past_expiry_post = client.post("/posts",  headers={"Authorization": f"Bearer {access_token}"}, json=Post_data.get("Olga past expiry attempt"))
# assert create_past_expiry_post.status_code == 422 # Olga attempted to create post past its expiry detail in request.
# assert create_past_expiry_post.json()["detail"] == "Cannot create post with past expiry time."

# Test TC07 - Tech browsing returns three posts with no initial reactions or comments

def test_TC07_Olga_Tech_browsing_return_3_posts_no_reactions_no_comments(client: TestClient):

    # 3 users register, login, and post:

    users = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post"}
    
    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users)
    (logins_users, access_tokens, payloads_users) = login_users(client,users)
    user_posted = user_post(client, access_tokens, posts_to_send)

    # Olga browses to check the posts:

    Olga_browse_posts = client.get("/posts?topic=Tech" , headers={"Authorization": f"Bearer {access_tokens["Olga"]}"})

    assert Olga_browse_posts.status_code == 200 # successful request check
    assert len(Olga_browse_posts.json()) == 3 # Olga gets readresponse of 3 posts.

    for post in Olga_browse_posts.json():
        assert post["comments"] == []
        assert post["like_count"] == 0
        assert post["dislike_count"] == 0

# Test TC08	Nick and Olga like Mary’s post

def test_TC08_Nick_n_Olga_like_Mary_post(client: TestClient):

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]

    posts_to_send = {"Mary":"Mary valid tech post"} # Only Mary posts
    
    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users_register_login) # registration
    (logins_users, access_tokens, payloads_users) = login_users(client,users_register_login) #logins

    users_posted = user_post(client, access_tokens, posts_to_send) # posts - Mary posts

    Mary_post_id = users_posted["Mary"].json()["post_id"]

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}

    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}

    users_react = {"Nick":Nick_reactions, "Olga":Olga_reactions}  

    # Reaction:

    # def user_react(client, post_id, users)

    # user_react(client, Mary_post_id, users_react, )

    # for i, usr in enumerate(users_react, start=1):
    #     users_reactions = client.put(f"/posts/{Mary_post_id}/reaction", headers={"Authorization": f"Bearer {access_tokens[usr]}"}, json={"value":"like"})
    #     assert users_reactions.status_code == 200
    #     assert users_reactions.json()["like_count"]==i # check the like counts are 1 and 2 for the 2 events of reactions

    user_react(client, access_tokens, users_posted, users_react) # post reactions and validate    


# TC09	Nestor likes Nick’s post and dislikes Mary’s post

def test_TC09_Nestor_like_Nick_dislike_Mary(client:TestClient):

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]

    (users_reg_status_codes, users_reg_reposnse_bodies) = register_users(client,users_register_login) # registration
    (logins_users, access_tokens, payloads_users) = login_users(client,users_register_login) #logins

    posts_to_send = {"Mary":"Mary valid tech post", "Nick": "Nick valid tech post"} # Nick and Mary posts
    users_posted = user_post(client, access_tokens, posts_to_send) # posts - Nick, Mary posts


    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":0, "dislike_count":1}}
    users_react = {"Nestor":Nestor_reactions}
    user_react(client, access_tokens, users_posted, users_react) # post reactions and validate
   
# TC10	Counts show Mary with two likes and one dislike, and Nick with one like

def test_TC10_Counts_Mary_and_Nick_reaction_counts(client:TestClient):

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]

    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post"}

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}
    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}
    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":2, "dislike_count":1}}
    users_react = {"Nick":Nick_reactions, "Olga":Olga_reactions, "Nestor":Nestor_reactions}  

    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_react)

    # Mary post

    Mary_post_id = users_posted["Mary"].json()["post_id"]
    Nick_post_id = users_posted["Nick"].json()["post_id"]

    # Olga checks Mary post, and sees the reaction_counts:

    user_browsing = "Olga"

    user_read_post = client.get(f"/posts/{Mary_post_id}", headers={"Authorization": f"Bearer {access_tokens[user_browsing]}"})
    
    assert user_read_post.status_code == 200
    assert user_read_post.json()["post_id"] == Mary_post_id
    assert user_read_post.json()["like_count"] == 2
    assert user_read_post.json()["dislike_count"] == 1

    user_read_post = client.get(f"/posts/{Nick_post_id}", headers={"Authorization": f"Bearer {access_tokens[user_browsing]}"})

    assert user_read_post.status_code == 200
    assert user_read_post.json()["post_id"] == Nick_post_id
    assert user_read_post.json()["like_count"] == 1
    assert user_read_post.json()["dislike_count"] == 0

# TC11	Mary’s attempt to like her own post is rejected

def test_TC11_Mary_self_reaction_on_own_post_rejected(client:TestClient):

#############

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]

    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post"}

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}
    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}
    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":2, "dislike_count":1}}
    users_react = {"Nick":Nick_reactions, "Olga":Olga_reactions, "Nestor":Nestor_reactions}  

    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_react)

##################

    # Mary post:
    Mary_post_id = users_posted["Mary"].json()["post_id"]

    # Mary attempt to self reaction:

    user_browsing = "Mary"

    user_read_post = client.put(f"/posts/{Mary_post_id}/reaction", headers={"Authorization": f"Bearer {access_tokens[user_browsing]}"}, json={"value":"like"})
    
    assert user_read_post.status_code == 403
    assert user_read_post.json()["detail"] == "User cannot react on own post."

# TC12	Nick and Olga each add at least two comments to Mary’s post

def test_TC12_Nick_and_Olga_comment_on_Mary(client:TestClient):
#############
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]

    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post"}

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}
    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}
    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":2, "dislike_count":1}}
    
    
    users_react = {"Nick":Nick_reactions, "Olga":Olga_reactions, "Nestor":Nestor_reactions}  

    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_react)

##################
    users_comment = {"Nick":{"Mary":["Hey Mary nice its Nick!1", "Hey Mary nice its Nick!2"]},"Olga":{"Mary":["Hey Mary nice its Olga!1", "Hey Mary nice its Olga!2"]}}

    user_comment(client, access_tokens, users_posted, users_comment)


# TC13	Browsing returns the correct reaction counts and comments

def test_TC13_Browsing_returns_reaction_counts_and_comments(client:TestClient):

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post"}

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}
    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}
    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":2, "dislike_count":1}}
    
    users_reactions = {"Nick":Nick_reactions, "Olga":Olga_reactions, "Nestor":Nestor_reactions}  
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)

##################
    users_comment = {"Nick":{"Mary":["Hey Mary nice its Nick!1", "Hey Mary nice its Nick!2"]},"Olga":{"Mary":["Hey Mary nice its Olga!1", "Hey Mary nice its Olga!2"]}}
    user_comment(client, access_tokens, users_posted, users_comment)
##################
    # Mary post:
    Mary_post_id = users_posted["Mary"].json()["post_id"]

    # Nestor browses:
    user_browsing = "Nestor"

    comments_response = client.get("/posts?topic=Tech", headers={"Authorization": f"Bearer {access_tokens[user_browsing]}"})

    assert comments_response.status_code == 200

    posts_commented = comments_response.json()

    posts_by_post_id = {post["post_id"] : post for post in posts_commented} # Dict Comprehension, AI assistance is used.

    mary_post = posts_by_post_id[Mary_post_id]

    assert mary_post["like_count"] == 2
    assert mary_post["dislike_count"] == 1
    assert len(mary_post["comments"]) == 4 # To validate comment count for Mary post

    # To validate comments are same 
    user_comments_set = set(users_comment["Nick"]["Mary"]) | set(users_comment["Olga"]["Mary"])

    mary_post_comments_set = {comment["content"] for comment in mary_post["comments"]}

    assert mary_post_comments_set == user_comments_set # Check that comments are same.

# TC14	Nestor creates a Health post
def test_TC14_Nestor_creates_health_post(client:TestClient):

#####################
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Nestor":"Nestor valid health post"}
    users_reactions = {}  
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)
#####################
    
    assert users_posted["Nestor"].status_code == 201
    assert users_posted["Nestor"].json()["author_id"]==4
    assert users_posted["Nestor"].json()["title"]=="Nestor health post"
    assert users_posted["Nestor"].json()["content"]=="This is my health post."


# TC15	Health browsing returns the appropriate Health post

def test_TC15_Olga_browsing_for_health_posts(client:TestClient):
    
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}
    users_reactions = {} 
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)
    ##########
    user_browsing = "Olga"
    Olga_read_post = client.get("/posts?topic=Health", headers={"Authorization": f"Bearer {access_tokens[user_browsing]}"}) # Olga browses health posts.
    ##########
    assert Olga_read_post.status_code == 200 #successful request
    assert len(Olga_read_post.json()) == 1 # reads one post (which is the health post of Nestor)
    assert Olga_read_post.json()[0]["author_id"] == 4 # Nestor id because he registered 4th
    assert Olga_read_post.json()[0]["topics"] == ["Health"]
    assert Olga_read_post.json()[0]["title"] == "Nestor health post"
    assert Olga_read_post.json()[0]["content"] == "This is my health post."

# TC16	Mary comments on Nestor’s live Health post
def test_TC16_Mary_comments_on_Nestor_health_post(client:TestClient):
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}
    users_reactions = {} 
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)

    Nestor_health_post_id = users_posted["Nestor"].json()["post_id"]

    user_commenting = "Mary"
    Mary_comment = "Hi Nestor, nice health post."

    Mary_commented = client.post(f"/posts/{Nestor_health_post_id}/comments", headers={"Authorization": f"Bearer {access_tokens[user_commenting]}"}, json = {"body":Mary_comment})

    assert Mary_commented.status_code == 201
    assert Mary_commented.json()["post_id"] == Nestor_health_post_id
    assert Mary_commented.json()["content"] == Mary_comment

# TC17	Mary’s attempted reaction after its expiry is rejected
def test_TC17_Mary_attempted_post_expiry_reaction_rejected(client:TestClient, clock):

## --- Setup at Test Clock Initialisation time --- ##
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}
    users_reactions = {} 
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)
    Nestor_health_post_id = users_posted["Nestor"].json()["post_id"]

## -- Setup at 7 minutes later when Nestor post is expired -- ##
    clock["now"] = test_clock_initialisation + timedelta(minutes=7)

    user_reacting = "Mary"

    Mary_reaction_attempt = client.put(f"/posts/{Nestor_health_post_id}/reaction", headers={"Authorization": f"Bearer {access_tokens[user_reacting]}"}, json={"value":"like"})

    assert Mary_reaction_attempt.status_code == 409 # Rejected Reaction
    assert Mary_reaction_attempt.json()["detail"] == "Post is expired."

#TC18	The expired Health post remains readable with its existing comment

def test_TC18_expired_health_post_and_comment_remain_readable(client: TestClient, clock):
    
## --- Setup at Test Clock Initialisation time --- ##
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}
    users_reactions = {} 
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)
## health post
    Nestor_health_post_id = users_posted["Nestor"].json()["post_id"]
## commenting health post
    user = "Mary"
    Mary_comment = "Hi Nestor, nice health post."
    Mary_commented = client.post(f"/posts/{Nestor_health_post_id}/comments", headers={"Authorization": f"Bearer {access_tokens[user]}"}, json = {"body":Mary_comment})
    assert Mary_commented.status_code == 201

## -- Setup at 7 minutes later when Nestor post is expired -- ##
    clock["now"] = test_clock_initialisation + timedelta(minutes=7)
## -- ##    
    Mary_read_post = client.get(f"/posts/{Nestor_health_post_id}", headers={"Authorization": f"Bearer {access_tokens[user]}"})
    assert Mary_read_post.status_code == 200 # successful read of comment and post
# test post details
    assert Mary_read_post.json()["post_id"] == Nestor_health_post_id
    assert Mary_read_post.json()["status"] == "Expired" # <- Post is expired
    assert Mary_read_post.json()["author_id"] == 4
    assert Mary_read_post.json()["title"] == "Nestor health post"
    assert Mary_read_post.json()["content"] == "This is my health post."
# test comment
    assert Mary_read_post.json()["comments"][0]["author_id"] == 3 # ID of Mary who had commented and registered 3rd.
    assert Mary_read_post.json()["comments"][0]["content"] == "Hi Nestor, nice health post."
    assert len(Mary_read_post.json()["comments"]) == 1 # One comment present for post.
# test reactions  
    assert Mary_read_post.json()["like_count"] == 0
    assert Mary_read_post.json()["dislike_count"] == 0

##TC19    Expired-post browsing for Sport returns an empty list when none exist

def test_TC19_Browsing_Expired_Sport_Post_return_empty(client:TestClient, clock):
    
## --- Setup at Test Clock Initialisation time --- ##
    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}
    users_reactions = {} 
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)
## health post
    Nestor_health_post_id = users_posted["Nestor"].json()["post_id"]
## commenting health post
    user = "Mary"
    Mary_comment = "Hi Nestor, nice health post."
    Mary_commented = client.post(f"/posts/{Nestor_health_post_id}/comments", headers={"Authorization": f"Bearer {access_tokens[user]}"}, json = {"body":Mary_comment})
    assert Mary_commented.status_code == 201

## -- Setup at 7 minutes later when Nestor post is expired -- ##
    clock["now"] = test_clock_initialisation + timedelta(minutes=7)

    browse_expired_sport_posts = client.get("/posts?topic=Sport&status=Expired",headers={"Authorization": f"Bearer {access_tokens[user]}"})

    assert browse_expired_sport_posts.status_code == 200
    assert browse_expired_sport_posts.json() == []

# TC20	Mary’s post is the most-active Tech post while the relevant Tech posts remain live

def test_TC20_Mary_most_active_Tech_post(client:TestClient, clock):

    users_register_login = ["Olga", "Nick", "Mary", "Nestor"]
    posts_to_send = {"Olga":"Olga valid tech post", "Nick":"Nick valid tech post", "Mary":"Mary valid tech post", "Nestor":"Nestor valid health post"}

    Nick_reactions = {"Mary": {"value":"like", "like_count":1, "dislike_count":0}}
    Olga_reactions = {"Mary": {"value":"like", "like_count":2, "dislike_count":0}}
    Nestor_reactions = {"Nick": {"value":"like", "like_count":1, "dislike_count":0}, "Mary": {"value":"dislike", "like_count":2, "dislike_count":1}}    
    users_reactions = {"Nick":Nick_reactions, "Olga":Olga_reactions, "Nestor":Nestor_reactions}  
    access_tokens, users_posted = setup_tests_register_login_post_react(client, users_register_login, posts_to_send, users_reactions)

##################
    users_comment = {"Nick":{"Mary":["Hey Mary nice its Nick!1", "Hey Mary nice its Nick!2"]},"Olga":{"Mary":["Hey Mary nice its Olga!1", "Hey Mary nice its Olga!2"]}}
    user_comment(client, access_tokens, users_posted, users_comment)
##################

## -- Setup at 7 minutes later when Nestor Health post is expired -- ##
    clock["now"] = test_clock_initialisation + timedelta(minutes=7)
## --- But Tech posts are Live --- ##

    # Mary post:
    Mary_post_id = users_posted["Mary"].json()["post_id"]

    # Nestor browses:
    user = "Nestor"
    get_most_active_tech_post = client.get("/topics/Tech/most-active", headers={"Authorization": f"Bearer {access_tokens[user]}"})

    assert get_most_active_tech_post.status_code == 200

    assert len(get_most_active_tech_post.json()) == 1 # We get one post as the most active.
    assert get_most_active_tech_post.json()[0]["post_id"] == Mary_post_id
    assert get_most_active_tech_post.json()[0]["author_id"] == 3 # Mary registered 3rd.
    assert get_most_active_tech_post.json()[0]["title"] == "Mary tech post"
    assert get_most_active_tech_post.json()[0]["content"] == "This is my post."
    assert get_most_active_tech_post.json()[0]["like_count"] == 2
    assert get_most_active_tech_post.json()[0]["dislike_count"] == 1 