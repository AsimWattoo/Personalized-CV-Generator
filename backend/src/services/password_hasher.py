from bcrypt import hashpw, gensalt, checkpw

class PasswordHasher:

    @staticmethod
    def hash(password: str):
        password_bytes = password.encode("utf-8")
        salt = gensalt(12)
        password_hash = hashpw(password_bytes, salt)
        return password_hash.decode("utf-8")

    @staticmethod
    def compare(password: str, hash: str):
        return checkpw(
            password.encode("utf-8"),
            hash.encode("utf-8")
        )