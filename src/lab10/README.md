# ЛР10 — Структуры данных: Stack, Queue, Linked List и бенчмарки
## Теория
**Стек** - структура, в которой элементы кладут и забирают только с одного конца. Работает по принципу LIFO: последним пришёл - первым вышел. Стек сделан на обычном `list`: вершина - это последний элемент, поэтому `append` и `pop` с конца работают быстро, за O(1).

**Очередь** - работает по принципу FIFO: первым пришёл - первым вышел. Элементы добавляются в конец, а берутся с начала. Очередь сделана на `collections.deque`: и добавить справа, и забрать слева можно за O(1). На обычном `list` забрать первый элемент (`pop(0)`) долго, за O(n), потому что все остальные элементы приходится сдвигать.

**Связный список** - цепочка узлов. В каждом узле лежит значение и ссылка на следующий узел, а у последнего узла ссылка равна `None`. Весь список задаётся ссылкой на первый узел (голову). Узлы лежат в памяти где угодно, поэтому добавить элемент в начало просто (O(1)), а добраться до элемента по номеру тяжело (O(n)): нужно идти от головы по ссылкам.

Сложность основных операций:

- стек на `list`: добавить, снять, посмотреть вершину - O(1)
- очередь на `deque`: добавить в конец, взять из начала - O(1)
- очередь на `list`: взять из начала через `pop(0)` - O(n)
- связный список: добавить в начало - O(1); добавить в конец, вставить по индексу, удалить, узнать длину, развернуть - O(n)
- обычный `list`: вставка в начало через `insert(0, x)` - O(n), доступ по индексу - O(1)

## Задание A - Стек и очередь (structures.py)

Стек - это функции над `list`: `stack_push` добавляет элемент на вершину, `stack_pop` снимает и возвращает верхний элемент (если стек пуст - `IndexError` с понятным сообщением), `stack_peek` показывает верхний элемент без удаления (если стек пуст - `None`), `stack_is_empty` проверяет, пуст ли стек.

Очередь - это функции над `deque`: `queue_enqueue` добавляет элемент в конец, `queue_dequeue` берёт элемент из начала (если очередь пуста - `IndexError`), `queue_peek` показывает первый элемент без удаления (если пуста - `None`), `queue_is_empty` проверяет, пуста ли очередь.

Функция `is_balanced(s)` проверяет скобки `()`, `[]`, `{}` за один проход со стеком: открывающую скобку кладём в стек, а когда встречаем закрывающую, снимаем верхнюю скобку из стека и смотрим, подходит ли она по паре. Если не подходит или стек уже пуст - последовательность неправильная. В конце стек должен быть пустым. Остальные символы игнорируются.

---
```python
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
```

![](../../images/lab10/structures.png)

## Задание B - Односвязный список (linked_list.py)

Единственный класс в работе - `Node`, у него два поля (`value` и `next`) и только конструктор. Всё остальное сделано функциями. Список задаётся ссылкой на голову: это либо `Node`, либо `None` (пустой список).

Важное правило: голова может измениться (например, при добавлении в начало), поэтому функции, которые могут её изменить, **возвращают новую голову**. Вызывать их нужно с присваиванием: `head = ll_prepend(head, x)`. Если не присвоить результат, `head` так и будет указывать на старую голову.

Функции:

- `ll_from_list(values)` - собирает связный список из обычного списка и возвращает голову; из пустого списка получается `None`
- `ll_to_list(head)` - превращает связный список обратно в обычный список
- `ll_length(head)` - считает узлы проходом от головы
- `ll_prepend(head, value)` - добавляет элемент в начало за O(1), возвращает новую голову
- `ll_append(head, value)` - добавляет элемент в конец (доходит до последнего узла), O(n)
- `ll_insert(head, idx, value)` - вставляет элемент на позицию `idx`; можно вставить в начало (`idx = 0`) и в конец (`idx` равен длине), при других индексах - `IndexError`
- `ll_remove(head, value)` - удаляет первое вхождение значения; если такого значения нет - `ValueError`
- `ll_reverse(head)` - разворачивает список на месте тремя ссылками `prev`, `cur`, `nxt`, без копирования значений
- `ll_repr(head)` - возвращает строку вида `[1] -> [2] -> [3] -> None`, для пустого списка - `None`

Список до и после `ll_reverse`:

```
до:    [0] -> [1] -> [2] -> [3] -> [4] -> None
после: [4] -> [3] -> [2] -> [1] -> [0] -> None
```

Как работает разворот: на каждом шаге запоминаем следующий узел (`nxt = cur.next`), потом разворачиваем ссылку назад (`cur.next = prev`) и сдвигаем `prev` и `cur` на шаг вперёд. Когда `cur` дошёл до `None`, в `prev` лежит бывший последний узел - он и становится новой головой. Запоминать `nxt` нужно, чтобы не потерять остаток списка после смены ссылки.

---

```python
if __name__ == "__main__":
    head = ll_from_list([1, 2, 3])
    print("from_list([1, 2, 3]):", ll_repr(head))
    print("to_list:", ll_to_list(head), "| length:", ll_length(head))

    head = ll_prepend(head, 0)
    print("prepend 0:", ll_repr(head))
    head = ll_append(head, 4)
    print("append 4:", ll_repr(head))
    head = ll_insert(head, 2, 99)
    print("insert(2, 99):", ll_repr(head))
    head = ll_remove(head, 99)
    print("remove 99:", ll_repr(head))

    print("ll_reverse")
    print("до:   ", ll_repr(head))
    head = ll_reverse(head)
    print("после:", ll_repr(head))

    print("Ошибки")
    try:
        ll_insert(head, 10, 5)
    except IndexError as e:
        print("insert вне диапазона -> IndexError:", e)
    try:
        ll_remove(head, 1000)
    except ValueError as e:
        print("remove отсутствующего -> ValueError:", e)
    print("пустой список:", ll_repr(None), "| from_list([]) is None:", ll_from_list([]) is None)
```

![](../../images/lab10/linked_list.png)

## Задание C - Бенчмарки (bench.py)

Через `timeit` измеряется время всей серии из `n` операций, для `n = 10 000` и `n = 100 000`:

- очередь: `n` раз `list.pop(0)` против `n` раз `deque.popleft()`
- вставка в начало: `n` раз `list.insert(0, x)` против `n` раз `head = ll_prepend(head, x)`

Результат (`data/lab10/bench.csv`). В колонках `list` и `deque_ll` время в секундах на всю серию (у очереди `deque_ll` - это `deque`, у вставки - связный список), а `ratio` показывает, во сколько раз `list` медленнее:

```
operation,n,list,deque_ll,ratio
queue_pop_front,10000,0.008143,0.000367,22.2
insert_front,10000,0.016841,0.001857,9.1
queue_pop_front,100000,1.121226,0.004486,249.9
insert_front,100000,1.709403,0.024608,69.5
```
---

```python
def main() -> None:
    '''
    Запускает бенчмарки, выводит таблицу в консоль и сохраняет её в CSV-файл
    '''
    csv_rows: list[tuple[str, int, str, str, str]] = []

    for n in [10_000, 100_000]:
        t_list = measure(lambda: list(range(n)), pop_all_list)
        t_deque = measure(lambda: deque(range(n)), pop_all_deque, repeats=5)
        csv_rows.append(("queue_pop_front", n, f"{t_list:.6f}", f"{t_deque:.6f}", f"{t_list / t_deque:.1f}"))

        t_list = measure(lambda: n, insert_front_list)
        t_ll = measure(lambda: n, prepend_linked_list, repeats=5)
        csv_rows.append(("insert_front", n, f"{t_list:.6f}", f"{t_ll:.6f}", f"{t_list / t_ll:.1f}"))

    header = ("operation", "n", "list", "deque_ll", "ratio")
    write_csv(csv_rows, "data/lab10/bench.csv", header=header)

    print(f"{'Operation':<16} | {'N':<8} | {'List':<10} | {'Deque/LL':<10} | {'Ratio':<8}")
    print("-" * 64)
    for operation, n, t_list, t_other, ratio in csv_rows:
        print(f"{operation:<16} | {n:<8} | {t_list:<10} | {t_other:<10} | {ratio:<8}")

if __name__ == "__main__":
    main()
```

![](../../images/lab10/bench.png)

## Выводы по бенчмаркам

**Почему `pop(0)` медленный.** Обычный `list` хранит ссылки на элементы в одном непрерывном массиве. Когда убирают первый элемент, все остальные приходится сдвинуть на одно место влево. Поэтому одна операция занимает время, пропорциональное длине списка (O(n)).

**Почему `ll_prepend` не замедляется с ростом `n`.** Для добавления в начало не нужно трогать остальные узлы. Функция создаёт один новый узел, записывает в его `next` старую голову и возвращает этот узел как новую голову. Количество действий всегда одинаковое и не зависит от длины списка (O(1)).
