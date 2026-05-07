from django.core.exceptions import ValidationError
from django.db import models

from books.models import Book
from users.models import User


class Borrowing(models.Model):
    borrow_date = models.DateField()
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(null=True, blank=True)
    book = models.ForeignKey(
        Book,
        on_delete=models.DO_NOTHING,
        related_name="borrowings_book")
    user = models.ForeignKey(
        User,
        on_delete=models.DO_NOTHING,
        related_name="borrowings_user")

    def clean(self):
        if self.borrow_date >= self.expected_return_date:
            raise ValidationError("expected return date cannot be earlier or equal to the borrow date")
        if self.actual_return_date and self.borrow_date > self.actual_return_date:
            raise ValidationError("actual return date cannot be earlier than the borrow date")
        if self.actual_return_date and self.actual_return_date > self.expected_return_date:
            raise ValidationError("expected date is expired")
