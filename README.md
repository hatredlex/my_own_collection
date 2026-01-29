# my_own_namespace.yandex_cloud_elk

Учебная Ansible Collection (Netology).

## Состав
- Module: `my_own_module` — создаёт/обновляет текстовый файл на удалённом хосте
- Role: `my_own_role` — обёртка над модулем с defaults

## Модуль my_own_module

### Параметры
- `path` (str, required): абсолютный путь к файлу
- `content` (str, required): содержимое файла
- `mode` (str, optional, default: `0644`): права
- `create_dirs` (bool, optional, default: `true`): создавать родительские директории

### Пример
```yaml
- name: Create file
  my_own_namespace.yandex_cloud_elk.my_own_module:
    path: /tmp/hello.txt
    content: "hello\n"
```

### Роль my_own_role
Defaults
- my_own_module_path: /tmp/my_own_module_demo.txt
- my_own_module_content: Hello from collection role!\n
- my_own_module_mode: "0644"
- my_own_module_create_dirs: true

### Playbook примерc
```yaml
- hosts: localhost
  connection: local
  gather_facts: false
  roles:
    - role: my_own_namespace.yandex_cloud_elk.my_own_role
```

### Сборка
```bash
ansible-galaxy collection build
```

### Установка из архива
```bash
ansible-galaxy collection install my_own_namespace-yandex_cloud_elk-1.0.0.tar.gz
```

---
