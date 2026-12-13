import sys
import timeit
from collections import deque


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1

    def dequeue(self):
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value


class PaymentQueue:
    def __init__(self):
        self.requests = deque()
        self.issued = 0


def money(value):
    return f"{value:,}".replace(",", ".") + "đ"


def submit(queue, phone_text, amount_text):
    phone = str(phone_text).strip()
    if len(phone) != 10 or phone[0] != "0" or not all("0" <= char <= "9" for char in phone):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    amount_string = str(amount_text).strip()
    digits = amount_string[1:] if amount_string.startswith(("+", "-")) else amount_string
    if not digits or not all("0" <= char <= "9" for char in digits):
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    amount = int(amount_string)
    if not 1000 <= amount <= 50_000_000:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    queue.issued += 1
    request = (f"YC{queue.issued:05d}", phone, amount)
    queue.requests.append(request)
    return request


def make_queue():
    queue = PaymentQueue()
    for phone, amount in [("0901112223", "150000"), ("0934556677", "2500000"), ("0987001122", "45000"), ("0909090909", "800000")]:
        submit(queue, phone, amount)
    return queue


def process(queue, k_text):
    try:
        k = int(str(k_text).strip())
    except (TypeError, ValueError):
        raise ValueError("Số yêu cầu phải là số nguyên dương")

    if k <= 0:
        raise ValueError("Số yêu cầu phải là số nguyên dương")
    if not queue.requests:
        raise ValueError("Không có yêu cầu đang chờ")

    completed = []
    for _ in range(min(k, len(queue.requests))):
        completed.append(queue.requests.popleft())
    return completed


def bench_drain(sizes):
    results = []
    for n in sizes:
        list_queue = list(range(n))
        linked_queue = LinkedQueue()
        for value in range(n):
            linked_queue.enqueue(value)
        deque_queue = deque(range(n))

        started = timeit.default_timer()
        while list_queue:
            list_queue.pop(0)
        list_ms = (timeit.default_timer() - started) * 1000

        started = timeit.default_timer()
        while linked_queue.head is not None:
            linked_queue.dequeue()
        linked_ms = (timeit.default_timer() - started) * 1000

        started = timeit.default_timer()
        while deque_queue:
            deque_queue.popleft()
        deque_ms = (timeit.default_timer() - started) * 1000

        results.append((n, list_ms, linked_ms, deque_ms))
    return results


def memory_report(n):
    list_queue = list(range(n))
    deque_queue = deque(range(n))
    return sys.getsizeof(list_queue), sys.getsizeof(deque_queue)
