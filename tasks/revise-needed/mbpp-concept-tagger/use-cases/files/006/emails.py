from re import findall


def find_emails(text):
    return sorted(set(findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text)))
