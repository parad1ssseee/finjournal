// Generated from docs/api/openapi.yaml. Do not edit.
export default {
  "Credentials": {
    "additionalProperties": false,
    "properties": {
      "login": {
        "pattern": "^[a-z0-9_]{3,32}$",
        "title": "Login",
        "type": "string"
      },
      "password": {
        "maxLength": 128,
        "minLength": 10,
        "title": "Password",
        "type": "string"
      }
    },
    "required": [
      "login",
      "password"
    ],
    "title": "Credentials",
    "type": "object"
  },
  "Refresh": {
    "additionalProperties": false,
    "properties": {
      "refresh": {
        "title": "Refresh",
        "type": "string"
      }
    },
    "required": [
      "refresh"
    ],
    "title": "Refresh",
    "type": "object"
  },
  "Tokens": {
    "additionalProperties": false,
    "properties": {
      "refresh": {
        "title": "Refresh",
        "type": "string"
      },
      "access": {
        "title": "Access",
        "type": "string"
      }
    },
    "required": [
      "refresh",
      "access"
    ],
    "title": "Tokens",
    "type": "object"
  },
  "Create": {
    "additionalProperties": false,
    "properties": {
      "kind": {
        "enum": [
          "income",
          "expense"
        ],
        "title": "Kind",
        "type": "string"
      },
      "amount": {
        "maximum": 99999999999,
        "minimum": 1,
        "title": "Amount",
        "type": "integer"
      },
      "category": {
        "enum": [
          "Продукты",
          "Транспорт",
          "Дом",
          "Досуг",
          "Здоровье",
          "Другое"
        ],
        "title": "Category",
        "type": "string"
      },
      "day": {
        "format": "date",
        "title": "Day",
        "type": "string"
      }
    },
    "required": [
      "kind",
      "amount",
      "category",
      "day"
    ],
    "title": "Create",
    "type": "object"
  },
  "Entry": {
    "additionalProperties": false,
    "properties": {
      "kind": {
        "title": "Kind",
        "type": "string"
      },
      "amount": {
        "maximum": 99999999999,
        "minimum": 1,
        "title": "Amount",
        "type": "integer"
      },
      "category": {
        "title": "Category",
        "type": "string"
      },
      "day": {
        "format": "date",
        "title": "Day",
        "type": "string"
      },
      "id": {
        "title": "Id",
        "type": "integer"
      },
      "state": {
        "title": "State",
        "type": "string"
      }
    },
    "required": [
      "kind",
      "amount",
      "category",
      "day",
      "id",
      "state"
    ],
    "title": "Entry",
    "type": "object"
  },
  "Limit": {
    "additionalProperties": false,
    "properties": {
      "month": {
        "pattern": "^(19|20)[0-9]{2}-(0[1-9]|1[0-2])$",
        "title": "Month",
        "type": "string"
      },
      "category": {
        "enum": [
          "Продукты",
          "Транспорт",
          "Дом",
          "Досуг",
          "Здоровье",
          "Другое"
        ],
        "title": "Category",
        "type": "string"
      },
      "amount": {
        "maximum": 99999999999,
        "minimum": 1,
        "title": "Amount",
        "type": "integer"
      }
    },
    "required": [
      "month",
      "category",
      "amount"
    ],
    "title": "Limit",
    "type": "object"
  },
  "History": {
    "additionalProperties": false,
    "properties": {
      "items": {
        "items": {
          "additionalProperties": false,
          "properties": {
            "kind": {
              "title": "Kind",
              "type": "string"
            },
            "amount": {
              "maximum": 99999999999,
              "minimum": 1,
              "title": "Amount",
              "type": "integer"
            },
            "category": {
              "title": "Category",
              "type": "string"
            },
            "day": {
              "format": "date",
              "title": "Day",
              "type": "string"
            },
            "id": {
              "title": "Id",
              "type": "integer"
            },
            "state": {
              "title": "State",
              "type": "string"
            }
          },
          "required": [
            "kind",
            "amount",
            "category",
            "day",
            "id",
            "state"
          ],
          "title": "Entry",
          "type": "object"
        },
        "title": "Items",
        "type": "array"
      },
      "total": {
        "title": "Total",
        "type": "integer"
      }
    },
    "required": [
      "items",
      "total"
    ],
    "title": "History",
    "type": "object"
  },
  "Group": {
    "additionalProperties": false,
    "properties": {
      "category": {
        "title": "Category",
        "type": "string"
      },
      "spent": {
        "title": "Spent",
        "type": "integer"
      },
      "limit": {
        "title": "Limit",
        "type": "integer"
      },
      "left": {
        "title": "Left",
        "type": "integer"
      }
    },
    "required": [
      "category",
      "spent",
      "limit",
      "left"
    ],
    "title": "Group",
    "type": "object"
  },
  "Report": {
    "additionalProperties": false,
    "properties": {
      "income": {
        "title": "Income",
        "type": "integer"
      },
      "expense": {
        "title": "Expense",
        "type": "integer"
      },
      "net": {
        "title": "Net",
        "type": "integer"
      },
      "groups": {
        "items": {
          "additionalProperties": false,
          "properties": {
            "category": {
              "title": "Category",
              "type": "string"
            },
            "spent": {
              "title": "Spent",
              "type": "integer"
            },
            "limit": {
              "title": "Limit",
              "type": "integer"
            },
            "left": {
              "title": "Left",
              "type": "integer"
            }
          },
          "required": [
            "category",
            "spent",
            "limit",
            "left"
          ],
          "title": "Group",
          "type": "object"
        },
        "title": "Groups",
        "type": "array"
      }
    },
    "required": [
      "income",
      "expense",
      "net",
      "groups"
    ],
    "title": "Report",
    "type": "object"
  },
  "Problem": {
    "additionalProperties": false,
    "properties": {
      "type": {
        "title": "Type",
        "type": "string"
      },
      "title": {
        "title": "Title",
        "type": "string"
      },
      "status": {
        "title": "Status",
        "type": "integer"
      },
      "request_id": {
        "title": "Request Id",
        "type": "string"
      },
      "fields": {
        "items": {
          "type": "string"
        },
        "title": "Fields",
        "type": "array"
      }
    },
    "required": [
      "type",
      "title",
      "status",
      "request_id",
      "fields"
    ],
    "title": "Problem",
    "type": "object"
  }
}
