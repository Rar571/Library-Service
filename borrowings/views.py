import datetime
import os

import requests
from django.utils import timezone
from dotenv import load_dotenv

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, DetailBorrowingSerializer, CreateBorrowingSerializer, ReturnBorrowingSerializer


load_dotenv()

def send_telegram_notification(
        borrow_date: datetime.date,
        expected_return_date: datetime.date,
        book: str,
        user: str,
):
    token = os.environ.get("TOKEN")
    chat_id = os.environ.get("CHAT_ID")
    text = (
        f"New borrowing is created\n"
        f"Borrow date: {borrow_date}\n"
        f"Expected return date: {expected_return_date}\n"
        f"Book's title: {book}\n"
        f"User: {user}"
    )
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    response = requests.post(url, json=payload)
    return response


class BorrowingViewSet(viewsets.ModelViewSet):
    queryset = Borrowing.objects.all()
    serializer_class = BorrowingSerializer
    permission_classes = (IsAuthenticated,)

    def get_serializer_class(self):
        if self.action == "list":
            return BorrowingSerializer
        elif self.action == "retrieve":
            return DetailBorrowingSerializer
        elif self.action == "create":
            return CreateBorrowingSerializer
        elif self.action == "return_borrowing":
            return ReturnBorrowingSerializer
        return BorrowingSerializer

    def perform_create(self, serializer):
        book = serializer.validated_data["book"]
        book.inventory -= 1
        book.save()
        serializer.save(user=self.request.user)

        borrowing = serializer.instance
        borrow_date = borrowing.borrow_date
        expected_return_date = borrowing.expected_return_date
        book = borrowing.book.title
        user = borrowing.user.__str__()

        send_telegram_notification(
            borrow_date=borrow_date,
            expected_return_date=expected_return_date,
            book=book,
            user=user
        )

    def get_queryset(self):
        if self.request.user.is_staff:
            return Borrowing.objects.all()
        queryset = Borrowing.objects.filter(user=self.request.user)
        is_active = self.request.query_params.get("is_active")
        if is_active and is_active.lower() == "true":
            return queryset.filter(
                actual_return_date__isnull=True,
            )
        if is_active and is_active.lower() == "false":
            return queryset.filter(actual_return_date__isnull=False)
        return queryset

    @action(
        methods=["POST"],
        detail=True,
    )
    def return_borrowing(self, request, pk=None):
        borrowing = self.get_object()
        if borrowing.actual_return_date:
            raise ValidationError("You cannot return twice")
        book = borrowing.book
        book.inventory += 1
        book.save()
        borrowing.actual_return_date = timezone.now().date()
        borrowing.save()
        serializer = BorrowingSerializer(borrowing)
        return Response(serializer.data)
