from math import ceil
from typing import Iterable, List, Sequence, Tuple

"""
This file contains a class that offers a paginated interface to a list of tasks.
"""
class TaskPaginator:
    """
    A simple paginated interface around a sequence of tasks.

    Behavior:
    - Pages are 1-based (first page is 1).
    - If tasks is not a sequence, it will be converted to a list.
    - page_size must be a positive integer.
    - Methods return lists (slices) of tasks for the requested page.
    """

    def __init__(self, tasks: Iterable, page_size: int = 50) -> None:
        self._tasks: List = list(tasks)
        if page_size <= 0:
            raise ValueError("page_size must be a positive integer")
        self.page_size: int = int(page_size)
        self._page: int = 1

    # Basic properties
    @property
    def total(self) -> int:
        "Total number of tasks."
        return len(self._tasks)

    @property
    def num_pages(self) -> int:
        "Total number of pages (0 if no tasks)."
        if self.total == 0:
            return 0
        return ceil(self.total / self.page_size)

    @property
    def page(self) -> int:
        "Current page number (1-based)."
        if self.num_pages == 0:
            return 0
        # ensure current page is within valid range
        return max(1, min(self._page, self.num_pages))

    # Core operations
    def _slice_for_page(self, page_number: int) -> slice:
        start = (page_number - 1) * self.page_size
        end = start + self.page_size
        return slice(start, end)

    def get_page(self, page_number: int = None) -> List:
        """
        Return the list of tasks for the given page number.
        If page_number is None, returns the current page.
        If page_number is out of range it will be clamped to the valid range.
        """
        if self.num_pages == 0:
            return []
        if page_number is None:
            page_number = self.page
        else:
            page_number = int(page_number)
            if page_number < 1:
                page_number = 1
            elif page_number > self.num_pages:
                page_number = self.num_pages
        s = self._slice_for_page(page_number)
        return self._tasks[s]

    def next_page(self) -> List:
        "Advance to the next page and return its items. If already at last page, stays there."
        if self.has_next:
            self._page += 1
        return self.get_page()

    def prev_page(self) -> List:
        "Move to the previous page and return its items. If already at first page, stays there."
        if self.has_prev:
            self._page -= 1
        return self.get_page()

    def goto_page(self, page_number: int) -> List:
        "Set current page to page_number (clamped) and return its items."
        if self.num_pages == 0:
            self._page = 0
            return []
        page_number = int(page_number)
        if page_number < 1:
            page_number = 1
        elif page_number > self.num_pages:
            page_number = self.num_pages
        self._page = page_number
        return self.get_page()

    def first_page(self) -> List:
        "Go to the first page and return its items."
        return self.goto_page(1)

    def last_page(self) -> List:
        "Go to the last page and return its items."
        if self.num_pages == 0:
            return []
        return self.goto_page(self.num_pages)

    # Convenience
    @property
    def has_next(self) -> bool:
        return self.page < self.num_pages

    @property
    def has_prev(self) -> bool:
        return self.page > 1

    def iter_pages(self) -> Iterable[Tuple[int, List]]:
        "Yield (page_number, items) for each page in order."
        for p in range(1, self.num_pages + 1):
            yield p, self.get_page(p)

    def update_tasks(self, tasks: Iterable) -> None:
        "Replace the underlying tasks and reset to first page."
        self._tasks = list(tasks)
        self._page = 1

    # dunder helpers
    def __len__(self) -> int:
        return self.total

    def __repr__(self) -> str:
        return f"<TaskPaginator page={self.page}/{self.num_pages} total={self.total} page_size={self.page_size}>"
