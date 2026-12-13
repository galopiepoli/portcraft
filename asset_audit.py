"""Check model texture links in the final generated resource pack."""
import json


def audit_assets(entries, namespace):
    missing = []
    substitutions = []
    checked = 0
    prefix = f"assets/{namespace}/models/"
    for path, data in entries.items():
        if not path.startswith(prefix) or not path.endswith('.json'):
            continue
        model = json.loads(data)
        parent = model.get('parent')
        if isinstance(parent, str):
            parent_ns, separator, parent_name = parent.partition(':')
            if not separator:
                parent_ns, parent_name = namespace, parent_ns
            if parent_ns == namespace:
                expected = f'assets/{namespace}/models/{parent_name}.json'
                if expected not in entries:
                    missing.append({'modelo': path, 'capa': 'parent', 'textura': parent, 'archivo': expected})
        textures = model.get('textures', {})
        if not isinstance(textures, dict):
            continue
        for layer, value in textures.items():
            if not isinstance(value, str) or value.startswith('#'):
                continue
            ns, sep, resource = value.partition(':')
            if not sep:
                ns, resource = namespace, ns
            if ns == 'minecraft':
                substitutions.append({'modelo': path, 'capa': layer, 'textura': value})
            elif ns == namespace:
                checked += 1
                expected = f'assets/{ns}/textures/{resource}.png'
                if expected not in entries:
                    missing.append({'modelo': path, 'capa': layer, 'textura': value, 'archivo': expected})
    models_checked = 0
    for path, data in entries.items():
        if not path.startswith(f"assets/{namespace}/items/") or not path.endswith('.json'):
            continue
        document = json.loads(data)
        def inspect(node):
            nonlocal models_checked
            if isinstance(node, list):
                for child in node:
                    inspect(child)
            elif isinstance(node, dict):
                if node.get('type') == 'minecraft:model' and isinstance(node.get('model'), str):
                    value = node['model']
                    ns, separator, resource = value.partition(':')
                    if not separator:
                        ns, resource = namespace, ns
                    if ns == namespace:
                        models_checked += 1
                        expected = f'assets/{ns}/models/{resource}.json'
                        if expected not in entries:
                            missing.append({'modelo': path, 'capa': 'model', 'textura': value, 'archivo': expected})
                for child in node.values():
                    inspect(child)
        inspect(document)
    return {'referencias_propias_comprobadas': checked, 'modelos_de_objetos_comprobados': models_checked,
            'faltantes': missing, 'referencias_minecraft': substitutions}
