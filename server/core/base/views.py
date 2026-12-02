from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


class BaseAPIView(APIView):
    """APIView base for every view in apps/.

    `get()` lists `get_queryset()`: paginated when the view sets
    `pagination_class`, a plain list otherwise. Views that serve something
    else on GET (e.g. a detail view) override `get()`.
    """

    queryset = None
    serializer_class = None
    pagination_class = None

    def get_queryset(self):
        return self.queryset.all()

    def get(self, request: Request, *args, **kwargs) -> Response:
        queryset = self.get_queryset()

        if self.pagination_class is None:
            serializer = self.serializer_class(queryset, many=True)
            return Response(serializer.data)

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = self.serializer_class(page, many=True)
        return paginator.get_paginated_response(serializer.data)
