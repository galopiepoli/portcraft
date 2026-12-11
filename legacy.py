"""Import literal Forge 1.6/1.7 crafting calls without running the Java source."""
import json
import re

from content import content_specs

TOKENS = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[A-Za-z_$][\w$]*|[0-9]+|[^\s]')
REGISTRATION = {
    "addRecipe": "shaped",
    "addShapedRecipe": "shaped",
    "addShapelessRecipe": "shapeless",
    "addSmelting": "smelting",
}
CLOSE = {"(": ")", "{": "}", "[": "]"}
REFERENCE = re.compile(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*")
PLAIN_ITEM_OPTIONS = {
    "setUnlocalizedName": "legacy_lang",
    "setTextureName": "texture",
    "setMaxStackSize": "stack",
    "setCreativeTab": "creative_tab",
}
PLAIN_BLOCK_OPTIONS = {
    "setBlockName": "legacy_lang",
    "setUnlocalizedName": "legacy_lang",
    "setBlockTextureName": "texture",
    "setTextureName": "texture",
    "setHardness": "hardness",
    "setResistance": "resistance",
    "setLightLevel": "light",
    "setCreativeTab": "creative_tab",
}
BLOCK_MATERIALS = {
    "Material.rock": ("stone", "pickaxe", True),
    "Material.iron": ("metal", "pickaxe", True),
    "Material.wood": ("wood", "axe", False),
    "Material.sand": ("sand", "shovel", False),
    "Material.cloth": ("wool", None, False),
}


def arguments(tokens, start, end):
    """Split a sequence at commas outside nested Java expressions."""
    chunks = []
    stack = []
    for index in range(start, len(tokens)):
        token = tokens[index]
        if not stack and token in {",", end}:
            if index > start:
                chunks.append(tokens[start:index])
            elif token == ",":
                raise ValueError("Argumento vacío.")
            if token == end:
                return chunks, index
            start = index + 1
        elif token in CLOSE:
            stack.append(CLOSE[token])
        elif token in CLOSE.values():
            if not stack or token != stack.pop():
                break
    raise ValueError("Expresión Java sin cierre válido.")


def array(tokens):
    if tokens[:5] != ["new", "Object", "[", "]", "{"]:
        return None
    values, last = arguments(tokens, 5, "}")
    if last != len(tokens) - 1:
        raise ValueError("Se esperaba un array literal Object[].")
    return values


def stack(tokens, result=False):
    count = 1
    metadata = None
    wrapped = tokens[:3] == ["new", "ItemStack", "("]
    if wrapped:
        values, end = arguments(tokens, 3, ")")
        if end != len(tokens) - 1 or not 1 <= len(values) <= 3:
            raise ValueError("Constructor ItemStack incompatible.")
        if len(values) >= 2:
            if len(values[1]) != 1 or not values[1][0].isdigit():
                raise ValueError("Cantidad de ItemStack no literal.")
            count = int(values[1][0])
        if len(values) == 3:
            if len(values[2]) != 1 or not values[2][0].isdigit():
                raise ValueError("Metadato de ItemStack no literal.")
            metadata = values[2][0]
        tokens = values[0]
    elif result:
        raise ValueError("El resultado debe ser un ItemStack literal.")
    identifier = "".join(tokens)
    if not REFERENCE.fullmatch(identifier) and not (wrapped and identifier.isdecimal()):
        raise ValueError("Referencia dinámica o constructor incompatible.")
    if not result and count != 1:
        raise ValueError("Cantidad de ingrediente distinta de 1.")
    return (f"{identifier}@{metadata}" if metadata is not None else identifier), count


def translate(values, kind, resolve, recipe_id):
    if kind == "shaped" and len(values) == 1:
        wrapper = values[0]
        wrappers = {"ShapedOreRecipe": "shaped", "ShapelessOreRecipe": "shapeless"}
        if len(wrapper) >= 4 and wrapper[0] == "new" and wrapper[1] in wrappers and wrapper[2] == "(":
            kind = wrappers[wrapper[1]]
            values, end = arguments(wrapper, 3, ")")
            if end != len(wrapper) - 1:
                raise ValueError("El registro Ore Dictionary tiene lógica adicional.")
    if len(values) < 2:
        raise ValueError("Faltan argumentos de la receta.")
    def mapped(old):
        target = resolve(old)
        if target is None:
            raise ValueError(f"Falta el alias {old}.")
        return target

    def ingredient(tokens):
        if len(tokens) == 1 and tokens[0].startswith('"'):
            ore = literal_string(tokens)
            return mapped("ore:" + ore)
        return mapped(stack(tokens)[0])

    if kind == "smelting":
        if len(values) != 3:
            raise ValueError("Se esperan entrada, resultado y experiencia.")
        result, count = stack(values[1], result=True)
        origin = values[0]
        input_id = mapped(origin[0]) if len(origin) == 1 and origin[0].isdecimal() else ingredient(origin)
        return {
            "type": kind, "id": recipe_id, "ingredient": input_id,
            "result": mapped(result), "count": count, "experience": legacy_number(values[2]),
        }

    result, count = stack(values[0], result=True)
    body = array(values[1]) if len(values) == 2 else None
    if body is None:
        body = values[1:]
    if kind == "shaped" and len(body) == 2 and body[0] == ["true"]:
        body = array(body[1]) or body
    if kind == "shaped" and body and body[0][:5] == ["new", "String", "[", "]", "{"]:
        rows, end = arguments(body[0], 5, "}")
        if end == len(body[0]) - 1:
            body = rows + body[1:]
    output = {"type": kind, "id": recipe_id, "result": mapped(result), "count": count}
    if kind == "shapeless":
        output["ingredients"] = [ingredient(value) for value in body]
        return output
    pattern = []
    while body and len(body[0]) == 1 and body[0][0].startswith('"'):
        pattern.append(json.loads(body[0][0]))
        body = body[1:]
    if not pattern or not body or len(body) % 2:
        raise ValueError("Se esperaban filas de texto y pares carácter/ingrediente.")
    key = {}
    for character, item in zip(body[::2], body[1::2]):
        if len(character) != 1 or not re.fullmatch(r"'[^'\\]'", character[0]):
            raise ValueError("Clave de receta no literal.")
        symbol = character[0][1]
        if symbol in key:
            raise ValueError(f"Símbolo repetido: {symbol}")
        key[symbol] = ingredient(item)
    output.update(pattern=pattern, key=key)
    return output


def source_tokens(files, warnings, mappings):
    budget = 16 * 1024 * 1024
    for path, contents in sorted(files.items()):
        if not path.endswith(".java"):
            continue
        if len(contents) > 512 * 1024:
            warnings.append(f"{path}: archivo Java omitido por tamaño.")
            continue
        if len(contents) > budget:
            warnings.append("Se alcanzó el límite de 16 MiB de fuentes por pasada.")
            break
        budget -= len(contents)
        try:
            source = contents.decode("utf-8-sig")
        except UnicodeError:
            warnings.append(f"{path}: se necesita una fuente Java UTF-8.")
            continue
        tokens = [match.group() for match in TOKENS.finditer(source)
                  if not match.group().startswith(("//", "/*"))]
        for index in range(1, len(tokens)):
            if tokens[index - 1] == ".":
                tokens[index] = mappings.get(tokens[index], tokens[index])
        yield path, tokens


def registered_calls(tokens, methods):
    for index in range(len(tokens) - 3):
        if (tokens[index:index + 2] == ["GameRegistry", "."] and tokens[index + 3] == "("
                and tokens[index + 2] in methods):
            yield index, tokens[index + 2]


def read_recipes(files, resolve, mappings):
    warnings = []
    recipes = []
    for path, tokens in source_tokens(files, warnings, mappings):
        calls = registered_calls(tokens, REGISTRATION)
        for call, (index, method) in enumerate(calls, 1):
            try:
                values, _ = arguments(tokens, index + 4, ")")
                recipes.append(translate(values, REGISTRATION[method], resolve, f"importada_{len(recipes) + 1}"))
            except ValueError as error:
                warnings.append(f"{path}, receta {call}: {error}")
    return recipes, warnings


def literal_string(value):
    if len(value) != 1 or not value[0].startswith('"'):
        raise ValueError("Se esperaba una cadena literal.")
    return json.loads(value[0])


def legacy_number(value):
    number = "".join(value).removesuffix("f").removesuffix("F")
    if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", number):
        raise ValueError("Se esperaba un número literal positivo.")
    return float(number)


def plain_content(tokens, kind):
    block = kind == "block"
    base = "Block" if block else "Item"
    if tokens[:3] != ["new", base, "("]:
        raise ValueError(f"El constructor no es un {base} básico.")
    values, end = arguments(tokens, 3, ")")
    if values and len(values[0]) == 1 and values[0][0].isdecimal():
        values = values[1:]
    result = {}
    if block:
        material = "".join(values[0]) if len(values) == 1 else ""
        if material not in BLOCK_MATERIALS:
            raise ValueError("Material de bloque dinámico o fuera del subconjunto compatible.")
        sound, tool, requires_tool = BLOCK_MATERIALS[material]
        result.update(sound=sound, mineable=tool, requires_tool=requires_tool)
    elif values:
        raise ValueError("El constructor contiene un argumento dinámico.")
    position = end + 1
    if tokens[position:position + 2] == ["{", "}"]:
        position += 2
    options = PLAIN_BLOCK_OPTIONS if block else PLAIN_ITEM_OPTIONS
    while position < len(tokens):
        if (position + 2 >= len(tokens) or tokens[position] != "." or tokens[position + 2] != "("
                or tokens[position + 1] not in options):
            raise ValueError(f"El {base} usa propiedades dinámicas o comportamiento propio.")
        key = options[tokens[position + 1]]
        values, end = arguments(tokens, position + 3, ")")
        if len(values) != 1:
            raise ValueError(f"{key}: se esperaba un argumento literal.")
        if key == "creative_tab":
            if not re.fullmatch(r"CreativeTabs\.tab[A-Za-z]+", "".join(values[0])):
                raise ValueError("La pestaña creativa usa una expresión personalizada.")
        elif key == "stack":
            if len(values[0]) != 1 or not values[0][0].isdecimal():
                raise ValueError("El tamaño de pila debe ser literal.")
            result[key] = int(values[0][0])
        elif key in {"hardness", "resistance", "light"}:
            number = legacy_number(values[0])
            if key == "light" and not 0 <= number <= 1:
                raise ValueError("La luz antigua debe estar entre 0 y 1.")
            result[key] = int(number * 15) if key == "light" else number
        else:
            text = literal_string(values[0])
            if not text:
                raise ValueError(f"{key}: el argumento está vacío.")
            prefix = "tile" if block else "item"
            result[key] = f"{prefix}.{text}.name" if key == "legacy_lang" else text
        position = end + 1
    return result


def field_assignment(tokens, field):
    matches = []
    for index, token in enumerate(tokens[:-1]):
        if token != field or tokens[index + 1] != "=":
            continue
        values, _ = arguments(tokens, index + 2, ";")
        if len(values) == 1:
            matches.append(values[0])
    if len(matches) != 1:
        raise ValueError("Se necesita una única asignación literal en la misma fuente.")
    return matches[0]


def read_content(files, mod_id, declared_ids, aliases, mappings):
    """Recover basic registry calls and leave custom classes for a reviewed plan."""
    warnings = []
    content = {"items": [], "blocks": []}
    methods = {"registerItem": "item", "registerBlock": "block"}
    imported_ids = set()
    generated_aliases = {}
    ambiguous_aliases = set()
    for path, tokens in source_tokens(files, warnings, mappings):
        for call, (index, method) in enumerate(registered_calls(tokens, methods), 1):
            try:
                values, _ = arguments(tokens, index + 4, ")")
                has_item_block = method == "registerBlock" and len(values) == 3 and values[1][-2:] == [".", "class"]
                if len(values) != 2 and not has_item_block:
                    raise ValueError("Se esperan una referencia y un ID literal, con ItemBlock.class opcional.")
                old_id = literal_string(values[-1])
                identifier = old_id if old_id in declared_ids else re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", old_id).lower()
                reference = "".join(values[0])
                if not REFERENCE.fullmatch(reference):
                    raise ValueError("La referencia del registro debe ser estática.")
                field = reference.rsplit(".", 1)[-1]
                kind = methods[method]
                if identifier in imported_ids:
                    raise ValueError(f"ID de registro repetido: {identifier}.")
                if identifier not in declared_ids:
                    if len(content[kind + "s"]) >= 250:
                        raise ValueError("Se alcanzó el límite de 250 registros importados.")
                    entry = plain_content(field_assignment(tokens, field), kind)
                    entry["id"] = identifier
                    content_specs({kind + "s": [entry]})
                    content[kind + "s"].append(entry)
                    imported_ids.add(identifier)
                    if has_item_block:
                        warnings.append(f"{path}: {identifier} conserva el bloque; ItemBlock personalizado requiere adaptación.")
                owner = path.rsplit("/", 1)[-1].removesuffix(".java")
                for alias in {field, reference, f"{owner}.{field}"}:
                    target = f"{mod_id}:{identifier}"
                    if alias in generated_aliases and generated_aliases[alias] != target:
                        ambiguous_aliases.add(alias)
                    generated_aliases[alias] = target
            except ValueError as error:
                warnings.append(f"{path}, {method} {call}: {error}")
    for alias in sorted(ambiguous_aliases - aliases.keys()):
        generated_aliases.pop(alias)
        warnings.append(f"Alias ambiguo: {alias}. Declara la correspondencia en aliases.")
    return content, generated_aliases, warnings
