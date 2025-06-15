from django.template import context as _django_context


def _basecontext_copy(self):
    duplicate = self.__class__.__new__(self.__class__)
    if hasattr(self, "__dict__"):
        duplicate.__dict__ = self.__dict__.copy()
    if hasattr(self, "dicts"):
        duplicate.dicts = self.dicts[:]
    return duplicate


# Work around Python 3.14 copy(super()) issue in Django BaseContext.__copy__.
_django_context.BaseContext.__copy__ = _basecontext_copy
