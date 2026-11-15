# Домашнее задание 6

- [Compare](compare/README.md) – рекурсивные сортировки и замеры времени.
- [Iterative](iterative/README.md) – итеративные сортировки.
- [K-th](k_th/README.md) – quickselect.

В каждой папке: `solution.py`, `test_solution.py` и README со схемой.
Каждый `solution.py` содержит все нужные ему алгоритмы и запускается напрямую.
Внутренние диапазоны записываются как `[left, right)`: правая граница не включается.
Все сортировки и quickselect работают с копией входного массива.

Все тесты из корня репозитория:

```bash
python3 -m unittest discover -s homework_6 -t . -v
```
