from getpass import getpass
from backend.models import Session, User
from backend.security import hasher
from backend.api import Credentials

if __name__ == "__main__":
    credentials = Credentials(email=input("New administrator email: ").strip().lower(), password=getpass("Password: "))
    with Session.begin() as s:
        s.add(User(email=credentials.email,password=hasher.hash(credentials.password),admin=True))
