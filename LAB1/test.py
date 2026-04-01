import time
import matplotlib.pyplot as plt
import nltk
from main import build_dictionary

# -------------------- подготовка корпуса --------------------
nltk.download('gutenberg')
nltk.download('punkt')

from nltk.corpus import gutenberg

texts = gutenberg.fileids()[:5]  # первые 5 текстов для примера
runs = 4  # количество прогонов для усреднения
max_words = {
    'bible-kjv.txt': 300_000  # ограничиваем размер для Библии
}

results = []

# -------------------- тест --------------------
for fileid in texts:
    text = gutenberg.raw(fileid)

    # обрезаем текст если есть ограничение
    if fileid in max_words:
        words = text.split()
        text = " ".join(words[:max_words[fileid]])

    num_words = len(text.split())

    total_time = 0.0
    for _ in range(runs):
        start = time.perf_counter()
        dictionary = build_dictionary(text)
        end = time.perf_counter()
        total_time += (end - start)

    elapsed_avg = total_time / runs
    lex_count = len(dictionary)
    results.append((fileid, num_words, elapsed_avg, lex_count))

    print(f"{fileid}: размер {num_words} слов, "
          f"среднее время {elapsed_avg:.4f} сек, "
          f"лексем {lex_count}")

# -------------------- сортировка по количеству слов --------------------
results.sort(key=lambda x: x[1])

# распаковываем для графика и таблицы
texts_sorted, sizes_sorted, avg_times_sorted, lex_counts_sorted = zip(*results)

# -------------------- таблица --------------------
print("\nТаблица результатов (по возрастанию размера текста):")
print(f"{'Текст':<30} | {'Размер текста':>12} | {'Время (сек)':>12} | {'Лексем':>7}")
print("-" * 70)
for fileid, s, t, l in results:
    print(f"{fileid:<30} | {s:12} | {t:12.4f} | {l:7}")

# -------------------- график --------------------
plt.figure(figsize=(10, 5))
plt.plot(sizes_sorted, avg_times_sorted, marker='o', linestyle='-', color='blue')
plt.xticks(sizes_sorted, texts_sorted, rotation=45, ha="right")
plt.xlabel("Размер текста (слов)")
plt.ylabel("Среднее время построения словаря (сек)")
plt.title("Производительность построения словаря (NLTK Gutenberg)")
plt.grid(True)
plt.tight_layout()
plt.show()