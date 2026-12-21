from pyrogram import Client

API_ID = int(input("API_ID: '32136218'))
API_HASH = input("API_HASH: 28215e6c98a8eae5e3756fb62396baf9')

with Client("homies_assistant", api_id=API_ID, api_hash=API_HASH) as app:
    print("\nSESSION_STRING:\n")
    print(app.export_session_string())
