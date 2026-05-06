from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from books.models import Book
from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, DetailBorrowingSerializer

from datetime import date

BORROWING_URL = reverse("borrowings:borrowing-list")


def sample_borrowing(book, user, **params) -> Borrowing:
    defaults = {
        "borrow_date": date(2012, 12, 5),
        "expected_return_date": date(2012, 12 ,8),
    }
    defaults.update(params)
    return Borrowing.objects.create(book=book, user=user, **defaults)


def detail_url(borrowing_id):
    return reverse("borrowings:borrowing-detail", args=(borrowing_id,))


class UnauthenticatedBorrowingApiTest(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_auth_required(self):
        res = self.client.get(BORROWING_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedBorrowingApiTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="test@test.com", password="testpassword"
        )
        self.client.force_authenticate(user=self.user)
        self.book = Book.objects.create(
            title="title",
            author="author",
            cover="Hard",
            inventory=98,
            daily_fee=90.00
        )

    def test_borrowings_list(self):
        book = Book.objects.create(
            title="title",
            author="author",
            cover="Hard",
            inventory=98,
            daily_fee=90.00
        )

        sample_borrowing(book, self.user)
        borrowings = Borrowing.objects.all()

        res = self.client.get(BORROWING_URL)
        serializer = BorrowingSerializer(borrowings, many=True)

        self.assertEqual(res.data, serializer.data)
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_filter_borrowings_by_is_active(self):
        borrowing_with_is_active_true = sample_borrowing(actual_return_date=None, book=self.book, user=self.user)
        borrowing_with_is_active_false = sample_borrowing(actual_return_date=date(2012, 12, 9), book=self.book, user=self.user)

        res_with_is_active_true = self.client.get(BORROWING_URL, {"is_active": True})
        res_with_is_active_false = self.client.get(BORROWING_URL, {"is_active": False})

        serializer_with_is_active_true = BorrowingSerializer(borrowing_with_is_active_true)
        serializer_with_is_active_false = BorrowingSerializer(borrowing_with_is_active_false)

        self.assertIn(serializer_with_is_active_true.data, res_with_is_active_true.data)
        self.assertIn(serializer_with_is_active_false.data, res_with_is_active_false.data)

    def test_borrowing_retrieve(self):
        borrowing = sample_borrowing(book=self.book, user=self.user)
        url = detail_url(borrowing.id)
        res = self.client.get(url)
        serializer = DetailBorrowingSerializer(borrowing)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data, serializer.data)

    def test_borrowing_create(self):
        payload = {
            "borrow_date": date(2012, 12, 5),
            "expected_return_date": date(2012, 12, 8),
            "book": self.book.id,
            "user": self.user.id
        }
        res = self.client.post(BORROWING_URL, payload)
        created_borrowing = Borrowing.objects.get(id=res.data["id"])
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

        self.assertEqual(payload["borrow_date"], created_borrowing.borrow_date)
        self.assertEqual(payload["expected_return_date"], created_borrowing.expected_return_date)
        self.assertEqual(payload["book"], created_borrowing.book.id)
        self.assertEqual(payload["user"], created_borrowing.user.id)

    def test_borrowing_update(self):
        borrowing = sample_borrowing(book=self.book, user=self.user)
        payload = {
            "borrow_date": date(2012, 12, 5),
            "expected_return_date": date(2012, 12, 8),
            "book": self.book,
            "user": self.user
        }
        url = detail_url(borrowing.id)
        res = self.client.put(url, payload)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        borrowing.refresh_from_db()

        for key in payload:
            self.assertEqual(payload[key], getattr(borrowing, key))

    def test_borrowing_delete(self):
        borrowing = sample_borrowing(book=self.book, user=self.user)
        url = detail_url(borrowing.id)
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
