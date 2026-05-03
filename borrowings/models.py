from django.db import models

from books.models import Book
from users.models import User


class Borrowing(models.Model):
    borrow_date = models.DateField()
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(null=True, blank=True)
    book_id = models.ForeignKey(
        Book,
        on_delete=models.DO_NOTHING,
        related_name="borrowings_book")
    user_id = models.ForeignKey(
        User,
        on_delete=models.DO_NOTHING,
        related_name="borrowings_user")
