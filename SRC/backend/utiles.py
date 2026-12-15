from pwdlib import PasswordHash


# plain password to hash_password function
password_hash:str = PasswordHash.recommended()
def get_hash_password(password):
    return password_hash.hash(password)

# plain password and hash_password verify function
def get_verify_password(plain_password, hash_password):
    return password_hash.verify(plain_password, hash_password)


