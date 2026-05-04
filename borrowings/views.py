from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from borrowings.models import Borrowing
from borrowings.serializers import BorrowingSerializer, DetailBorrowingSerializer, CreateBorrowingSerializer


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
