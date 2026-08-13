import argparse
import json
import os
import google.auth.transport.requests
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def authorize(client_secret_path: str = "client_secret.json", token_out_path: str = "token.json"):
    """Run this ONCE per channel, locally, to produce a token file."""
    flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
    creds = flow.run_local_server(port=0)
    with open(token_out_path, "w") as f:
        f.write(creds.to_json())
    print(f"Saved {token_out_path} — copy its contents into that channel's YT_TOKEN_<id> GitHub secret.")


def _load_credentials() -> Credentials:
    # In CI, secrets are written to these paths by the workflow before this runs.
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(google.auth.transport.requests.Request())
    return creds


def upload_video(file_path: str, title: str, description: str, tags: list[str]) -> str:
    creds = _load_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags,
            "categoryId": "24",  # Entertainment
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = request.execute()
    video_id = response["id"]
    print(f"Uploaded: https://youtube.com/shorts/{video_id}")
    return video_id


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorize", action="store_true", help="One-time local OAuth setup")
    parser.add_argument("--client-secret", default="client_secret.json", help="Path to this channel's client_secret.json")
    parser.add_argument("--token-out", default="token.json", help="Where to save this channel's token")
    args = parser.parse_args()
    if args.authorize:
        authorize(args.client_secret, args.token_out)