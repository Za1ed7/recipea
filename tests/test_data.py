from recipea.data import Recipe, parse_ingredients


def test_parse_pipe_separated_ingredients():
    assert parse_ingredients("мука|яйца|сахар") == ("мука", "яйца", "сахар")


def test_parse_python_list_string_safely():
    assert parse_ingredients("['мука', 'яйца']") == ("мука", "яйца")


def test_parse_json_list_string():
    assert parse_ingredients('["мука", "яйца"]') == ("мука", "яйца")


def test_parse_ingredients_deduplicates_and_trims():
    assert parse_ingredients(" мука ; яйца ; мука ") == ("мука", "яйца")


def test_empty_ingredients():
    assert parse_ingredients("") == ()


def test_searchable_text_weights_ingredients_more_than_once():
    recipe = Recipe("Пирог", ("вишня", "мука"), "Выпекать")
    text = recipe.searchable_text
    assert text.count("пирог") == 2
    assert text.count("вишня") == 3
    assert text.count("выпекать") == 2


def test_load_recipes_accepts_report_legacy_column_names(tmp_path):
    from recipea.data import load_recipes

    csv_path = tmp_path / "legacy.csv"
    csv_path.write_text(
        'name,nor_ingridients,instructions\n"Cherry cake","flour|cherry","Bake it"\n',
        encoding="utf-8",
    )
    recipes, digest = load_recipes(csv_path)
    assert len(recipes) == 1
    assert recipes[0].name == "Cherry cake"
    assert recipes[0].ingredients == ("flour", "cherry")
    assert recipes[0].instructions == "Bake it"
    assert len(digest) == 64
