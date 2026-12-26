from bcrypt import hashpw, gensalt

class PasswordHasher:

    @staticmethod
    def hash(password: str):
        password_bytes = password.encode("utf-8")
        salt = gensalt(12)
        password_hash = hashpw(password_bytes, salt)
        return password_hash

    @staticmethod
    def compare(password: str, hash: str):
        new_hash = PasswordHasher.hash(password)
        return new_hash == hash