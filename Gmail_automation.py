import os
from google_auth_oauthlib.flow import InstalledAppFlow # ensure the flow of autenctication for sucessfull connection
from google.oauth2.credentials import Credentials  # granting credentials to  the program
from googleapiclient.discovery import build #
from google.auth.transport.requests import Request



def delete_forever():
    try:
        thread1=ezgmail.search("in:trash",maxResults=3)
        for thread in thread1:
            thread.delete()
    except Exception as e:
        print("delete mails trashed failed",e)


def sendmail():
    ezgmail.send('saranathrajaram.k01@gmail.com','Test mail', 'hello this is a test message  ThankYou')

def readmails_move_to_trash():
    thread=ezgmail.search("is:read")
    print("no.of read mails : ", len(thread) )
    try:
        for i in thread:
            i.trash()
            print("read mails trashed succesfully")
    except Exception as e:
        print("read mails trashed failed",e)


# delete_forever()


def cred_update():

    SCOPES = [
        "https://mail.google.com/"
    ]

    creds = None

    # 1. Existing token
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    # 2. Token expired → refresh automatically
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

        # Save refreshed credentials
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    # 3. No valid credentials → first-time login
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json",
            SCOPES
        )

        creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    # 4. Create Gmail API service
    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    print("Gmail connected successfully!")

    return service


# Get Gmail service
service = cred_update()


# try deletion
try:
    results=service.users().messages().list(
        userId='me',
        maxResults=3,
        labelIds=["TRASH"]
    ).execute()

    messages=results.get('messages',[])

    print("Number of messages :", len(messages))
    if len(messages)>0:
        print("0 mails in trash!")
        break
    else:
        for message in messages:
            message_id=message["id"]

            print("deleting message id",message_id)

            service.users().messages().delete(
                userId='me',
                id=message_id
            ).execute()

            print("permanently deleting message id",message_id)

except Exception as e:
    print("error :",repr(e))