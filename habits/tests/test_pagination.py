from habits.pagination import HabitPagination


class TestPagination:

    def test_pagination_default_page_size(self):
        """Тест размера страницы по умолчанию"""
        pagination = HabitPagination()
        assert pagination.page_size == 5
        assert pagination.page_size_query_param == "page_size"
        assert pagination.max_page_size == 50

    def test_pagination_custom_page_size(self):
        """Тест кастомного размера страницы"""
        pagination = HabitPagination()
        pagination.page_size = 10
        assert pagination.page_size == 10
