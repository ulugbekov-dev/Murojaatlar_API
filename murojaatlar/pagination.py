from rest_framework.pagination import PageNumberPagination


class Sahifalash(PageNumberPagination):
    page_size = 10
    page_size_query_param = "hajm"
    max_page_size = 50
