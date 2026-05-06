from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from books.models import Book
from books.serializers import BookSerializer

BOOKS_URL = reverse("books:book-list")


def detail_url(book_id):
    return reverse("books:book-detail", args=(book_id,))


def sample_book(**params) -> Book:
    defaults = {
        "title": "title1",
        "author": "author1",
        "cover": "Hard",
        "inventory": 24,
        "daily_fee": 89.00
    }
    defaults.update(params)
    return Book.objects.create(**defaults)


class AuthenticatedBookApiTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="test@test.com", password="testpassword"
        )
        self.client.force_authenticate(self.user)

    def test_books_list(self):
        sample_book()

        res = self.client.get(BOOKS_URL)
        books = Book.objects.all()
        serializer = BookSerializer(books, many=True)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data, serializer.data)

    def test_book_retrieve(self):
        book = sample_book()
        url = detail_url(book.id)
        res = self.client.get(url)
        serializer = BookSerializer(book)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data, serializer.data)


class AdminBookTests(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="test@test.com", password="testpassword", is_staff=True
        )
        self.client.force_authenticate(self.user)

    def test_create_book(self):
        payload = {
            "title": "title2",
            "author": "author2",
            "cover": "Hard",
            "inventory": 65,
            "daily_fee":98.00
        }
        res = self.client.post(BOOKS_URL, payload)
        created_book = Book.objects.get(id=res.data["id"])
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        for key in payload:
            self.assertEqual(payload[key], getattr(created_book, key))

    def test_update_book(self):
        book = sample_book()
        payload = {
            "title": "title2",
            "author": "author2",
            "cover": "Hard",
            "inventory": 65,
            "daily_fee": 98.00
        }
        url = detail_url(book.id)
        res = self.client.put(url, payload)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        book.refresh_from_db()

        for key in payload:
            self.assertEqual(payload[key], getattr(book, key))

    def test_delete_book(self):
        book = sample_book()
        url = detail_url(book.id)
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
