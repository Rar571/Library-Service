from django.utils import timezone

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, DetailBorrowingSerializer, CreateBorrowingSerializer, ReturnBorrowingSerializer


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

    def get_queryset(self):
        if self.request.user.is_staff:
            return Borrowing.objects.all()
        queryset = Borrowing.objects.filter(user=self.request.user)
        is_active = self.request.query_params.get("is_active")
        if is_active:
            return queryset.filter(
                actual_return_date__isnull=True,
            )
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
