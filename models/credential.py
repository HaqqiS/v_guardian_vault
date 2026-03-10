from abc import ABC, abstractmethod

# Interface (Abstract Base Class)
class Displayable(ABC):
    @abstractmethod
    def display_info(self):
        pass

# Base Class
class BaseCredential(Displayable):
    def __init__(self, title, username, password):
        self.title = title
        self.username = username
        self.__password = password  # Private attribute (Encapsulation)

    @property
    def password(self):
        return self.__password

    def display_info(self):
        return f"Title: {self.title} | User: {self.username}"

# Inheritance: Web Credential
class WebCredential(BaseCredential):
    def __init__(self, title, username, password, url):
        super().__init__(title, username, password)
        self.url = url

    # Polymorphism: Mengubah cara display khusus Web
    def display_info(self):
        base = super().display_info()
        return f"[WEB] {base} | URL: {self.url}"

# Inheritance: App Credential
class AppCredential(BaseCredential):
    def __init__(self, title, username, password, package_name):
        super().__init__(title, username, password)
        self.package_name = package_name

    def display_info(self):
        base = super().display_info()
        return f"[APP] {base} | Package: {self.package_name}"