from collections import deque
from typing import Any

def stack_push(st: list, item) -> None:
    '''
    Добавляем элемент на вершину стека
    '''
    st.append(item)

def stack_pop(st: list) -> Any:
    '''
    Снимаем верхний элемент стека и возвращаем его.
    '''
    if not st:
        raise IndexError("Нельзя снять элемент: стек пуст")
    return st.pop()

def stack_peek(st: list) -> Any | None:
    '''
    Возвращаем верхний элемент стека без удаления
    '''
    if not st:
        return None
    return st[-1]

def stack_is_empty(st: list) -> bool:
    if len(st) == 0:
        return True
    return False

def queue_enqueue(q: deque, item) -> None:
    '''
    Добавляем элемент item в конец очереди q
    '''
    q.append(item)

def queue_dequeue(q: deque) -> Any:
    '''
    Берем элемент из начала очереди и возвращаем его
    '''
    if not q:
        raise IndexError("Нельзя взять элемент: очередь пуста")
    return q.popleft()

def queue_peek(q: deque) -> Any | None:
    '''
    Возвращаем первый элемент очереди без удаления
    '''
    if not q:
        return None
    return q[0]

def queue_is_empty(q: deque) -> bool:
    '''
    Проверяем, пуста ли очередь
    '''
    if not q:
        return True
    return False

def is_balanced(s: str) -> bool:
    """
    Проверяет скобочную последовательность для скобок (), [], {}.
    Все остальные символы игнорируются. Решение - один проход со стеком.
    is_balanced("([]{})") -> True
    is_balanced("([)]")   -> False
    is_balanced("((")     -> False
    is_balanced("")       -> True
    """
    brackets = {")":"(", "}":"{", "]":"["}
    stack = []
    for char in s:
        if char in "({[":
            stack_push(stack, char)
        elif char in brackets:
            if stack_is_empty(stack) or stack_pop(stack) != brackets[char]:
                return False

    return stack_is_empty(stack)

if __name__ == "__main__":
    print("Стек")
    st = []
    stack_push(st, 1)
    stack_push(st, 2)
    stack_push(st, 3)
    print("Стек после push 1, 2, 3:", st)
    print("peek:", stack_peek(st), "стек после peek:", st)
    print("pop:", stack_pop(st), "стек после pop:", st)
    print("is_empty:", stack_is_empty(st))
    print("peek на пустой стек:", stack_peek([]))
    try:
        stack_pop([])
    except IndexError as e:
        print("pop на пустой стек:", e)


    print("Очередь")
    q = deque()
    queue_enqueue(q, "a")
    queue_enqueue(q, "b")
    queue_enqueue(q, "c")
    print("Очередь после enqueue 'a', 'b', 'c':", list(q))
    print("peek:", queue_peek(q), "очередь после peek:", list(q))
    print("dequeue:", queue_dequeue(q), "очередь после dequeue:", list(q))
    print("is_empty:", queue_is_empty(q))
    try:
        queue_dequeue(deque())
    except IndexError as e:
        print("dequeue пустой очереди:", e)

    print("Скобочная последовательность через стек")
    for text in ["([]{})", "([)]", "((", "", "a(b)c", ")("]:
        print(f"{text} -> {is_balanced(text)}")