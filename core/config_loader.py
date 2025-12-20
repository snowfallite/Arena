from yaml import safe_load


class ConfigLoader:
    def __init__(self, yaml_file):
        with open(yaml_file, "r") as f:
            self.data = safe_load(f)
        print(f"[CONFIG_LOADER] Путь конфига: {yaml_file}")
        self.categories = list(self.data["categories"].keys())
        print(f"[CONFIG_LOADER] Категории: {self.categories}")
        self.index: int = 0

    def get_categories(self):
        """Возвращает список всех категорий"""
        return self.categories

    def get_prompts(self):
        """Возвращает строки текущей категории"""
        if self.index < len(self.categories):
            category = self.categories[self.index]
            return self.data["categories"].get(category, [])
        return []

    def current_category(self):
        """Возвращает текущую категорию"""
        if self.index < len(self.categories):
            return self.categories[self.index]
        return None

    def increase(self):
        """
        Переключается на следующую категорию и возвращает её имя.
        Если достигнут конец списка, возвращает None.
        """
        self.index += 1
        if self.index >= len(self.categories):
            print("[CONFIG_LOADER] Достигнут конец категорий")
            return None

        return self.current_category()

    # def check(self):
    #     index = self.index + 1
    #     if index >= len(self.categories):
    #         return None
    #     else:
    #         return len(self.categories)
