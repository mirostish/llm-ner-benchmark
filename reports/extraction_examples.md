# Legal Information Extraction Examples

Actual YandexGPT responses generated
during the legal extraction experiment.

All source documents are synthetic.

## legal_001: supply

### Source Document

```text
Договор поставки от 12.01.2026. Поставщик: ООО «Альфа», ИНН 0000000001, КПП 000000001. Покупатель: ООО «Бета», ИНН 0000000002, КПП 000000002. Стоимость поставки составляет 250 000 рублей. Срок поставки — 15 календарных дней. Договор действует до 31.12.2026.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Альфа»",
      "role": "Поставщик",
      "inn": "0000000001",
      "kpp": "000000001"
    },
    {
      "name": "ООО «Бета»",
      "role": "Покупатель",
      "inn": "0000000002",
      "kpp": "000000002"
    }
  ],
  "signing_date": "12.01.2026",
  "valid_until": "31.12.2026",
  "amounts": [
    {
      "value": "250 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "15 календарных дней"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Альфа»",
      "role": "Поставщик",
      "inn": "0000000001",
      "kpp": "000000001"
    },
    {
      "name": "ООО «Бета»",
      "role": "Покупатель",
      "inn": "0000000002",
      "kpp": "000000002"
    }
  ],
  "signing_date": "12.01.2026",
  "valid_until": "31.12.2026",
  "amounts": [
    {
      "value": "250 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "15 календарных дней"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---

## legal_002: lease

### Source Document

```text
Договор аренды от 01.02.2026. Арендодатель: ООО «Гамма». Арендатор: ООО «Дельта». Ежемесячная арендная плата составляет 75 000 рублей. Обеспечительный платёж — 150 000 рублей. Срок оплаты — 5 рабочих дней. Договор действует до 01.02.2027.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Гамма»",
      "role": "Арендодатель",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Дельта»",
      "role": "Арендатор",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "01.02.2026",
  "valid_until": "01.02.2027",
  "amounts": [
    {
      "value": "75 000",
      "currency": "RUB"
    },
    {
      "value": "150 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "5 рабочих дней"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Гамма»",
      "role": "Арендодатель",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Дельта»",
      "role": "Арендатор",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "01.02.2026",
  "valid_until": "01.02.2027",
  "amounts": [
    {
      "value": "75 000",
      "currency": "RUB"
    },
    {
      "value": "150 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "5 рабочих дней"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---

## legal_003: services

### Source Document

```text
Договор оказания услуг от 15.03.2026. Заказчик: ООО «Вектор», ИНН 0000000003. Исполнитель: ООО «Спектр», ИНН 0000000004. Цена услуг составляет 5 000 долларов США. Срок выполнения — 30 календарных дней. Срок оплаты — 10 рабочих дней.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Вектор»",
      "role": "Заказчик",
      "inn": "0000000003",
      "kpp": null
    },
    {
      "name": "ООО «Спектр»",
      "role": "Исполнитель",
      "inn": "0000000004",
      "kpp": null
    }
  ],
  "signing_date": "15.03.2026",
  "valid_until": null,
  "amounts": [
    {
      "value": "5 000",
      "currency": "USD"
    }
  ],
  "deadlines": [
    "30 календарных дней",
    "10 рабочих дней"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Вектор»",
      "role": "Заказчик",
      "inn": "0000000003",
      "kpp": null
    },
    {
      "name": "ООО «Спектр»",
      "role": "Исполнитель",
      "inn": "0000000004",
      "kpp": null
    }
  ],
  "signing_date": "15.03.2026",
  "valid_until": null,
  "amounts": [
    {
      "value": "5 000",
      "currency": "USD"
    }
  ],
  "deadlines": [
    "30 календарных дней",
    "10 рабочих дней"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---

## legal_004: nda

### Source Document

```text
Соглашение о конфиденциальности от 20.04.2026. Раскрывающая сторона: ООО «Модуль». Получающая сторона: ООО «Контур». Срок соблюдения конфиденциальности — 24 месяца.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Модуль»",
      "role": "Раскрывающая сторона",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Контур»",
      "role": "Получающая сторона",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "20.04.2026",
  "valid_until": null,
  "amounts": null,
  "deadlines": [
    "24 месяца"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Модуль»",
      "role": "Раскрывающая сторона",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Контур»",
      "role": "Получающая сторона",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "20.04.2026",
  "valid_until": null,
  "amounts": null,
  "deadlines": [
    "24 месяца"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---

## legal_005: missing_data

### Source Document

```text
Проект соглашения. Стороны планируют обмениваться информацией. Финансовые условия и сроки обязательств будут определены отдельным документом.
```

### Generated JSON

```json
{
  "parties": [],
  "signing_date": null,
  "valid_until": null,
  "amounts": [],
  "deadlines": []
}
```

### Reference JSON

```json
{
  "parties": [],
  "signing_date": null,
  "valid_until": null,
  "amounts": null,
  "deadlines": null
}
```

### Evaluation Results

- Strict Exact Match: False
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

### Mismatches

```json
[
  {
    "field": "amounts",
    "expected": null,
    "actual": []
  },
  {
    "field": "deadlines",
    "expected": null,
    "actual": []
  }
]
```

---

## legal_006: ocr_noise

### Source Document

```text
Дог0вор от 10.05.2026. П0ставщик: ООО «Ори0н», ИНH 0000000005, КПП 000000005. П0купатель: ООО «Импульс», ИНН 0000000006, КПП 000000006. Стоим0сть: 320 000 рублей. Срок п0ставки: 20 дней.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Ори0н»",
      "role": "П0ставщик",
      "inn": "0000000005",
      "kpp": "000000005"
    },
    {
      "name": "ООО «Импульс»",
      "role": "П0купатель",
      "inn": "0000000006",
      "kpp": "000000006"
    }
  ],
  "signing_date": "10.05.2026",
  "valid_until": null,
  "amounts": [
    {
      "value": "320 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "20 дней"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Ори0н»",
      "role": "П0ставщик",
      "inn": "0000000005",
      "kpp": "000000005"
    },
    {
      "name": "ООО «Импульс»",
      "role": "П0купатель",
      "inn": "0000000006",
      "kpp": "000000006"
    }
  ],
  "signing_date": "10.05.2026",
  "valid_until": null,
  "amounts": [
    {
      "value": "320 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "20 дней"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---

## legal_007: multicurrency

### Source Document

```text
Дополнительное соглашение от 18.06.2026. Заказчик: ООО «Пик». Исполнитель: ООО «Старт». Стоимость оборудования — 12 000 евро. Стоимость доставки — 80 000 рублей. Оплата оборудования производится до 15.07.2026. Соглашение действует до 30.09.2026.
```

### Generated JSON

```json
{
  "parties": [
    {
      "name": "ООО «Пик»",
      "role": "Заказчик",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Старт»",
      "role": "Исполнитель",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "18.06.2026",
  "valid_until": "30.09.2026",
  "amounts": [
    {
      "value": "12 000",
      "currency": "EUR"
    },
    {
      "value": "80 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "до 15.07.2026"
  ]
}
```

### Reference JSON

```json
{
  "parties": [
    {
      "name": "ООО «Пик»",
      "role": "Заказчик",
      "inn": null,
      "kpp": null
    },
    {
      "name": "ООО «Старт»",
      "role": "Исполнитель",
      "inn": null,
      "kpp": null
    }
  ],
  "signing_date": "18.06.2026",
  "valid_until": "30.09.2026",
  "amounts": [
    {
      "value": "12 000",
      "currency": "EUR"
    },
    {
      "value": "80 000",
      "currency": "RUB"
    }
  ],
  "deadlines": [
    "до 15.07.2026"
  ]
}
```

### Evaluation Results

- Strict Exact Match: True
- Semantic Exact Match: True
- JSON Validity: True
- Schema Validity: True
- Truncated: False

---
