from django.template.context_processors import request
from rest_framework import serializers

from books.models import Book
from books.serializers import BookSerializer
from borrowings.models import Borrowing
from users.models import User

class BorrowingSerializer(serializers.ModelSerializer):
    book = serializers.SlugRelatedField(
        many=False,
        read_only=True,
        slug_field="title"
    )
    user = serializers.StringRelatedField(
        read_only=True
    )

    class Meta:
        model = Borrowing
        fields = ("id", "borrow_date", "expected_return_date",
                  "actual_return_date", "book", "user")


class DetailBorrowingSerializer(BorrowingSerializer):
    book = BookSerializer(read_only=True)
    user = serializers.StringRelatedField(read_only=True)


class CreateBorrowingSerializer(serializers.ModelSerializer):
    book = serializers.PrimaryKeyRelatedField(
        many=False,
        read_only=False,
        queryset=Book.objects.all()
    )

    class Meta:
        model = Borrowing
        fields = ("id", "borrow_date", "expected_return_date", "book")

    def validate(self, attrs):
        if attrs["book"].inventory == 0:
            raise serializers.ValidationError("Book's inventory cannot be 0")
        return attrs


class ReturnBorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = []
