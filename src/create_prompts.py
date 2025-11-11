import json

def _create_table_and_column_info(data, columns_info):
    info = f"""
<table>
<table_name>
{data["table_name"]}
</table_name>

<table_description>
{data["description"]}
</table_description>

<columns>
{columns_info}
</columns>

<table_instructions>
{data["instructions"]}
</table_instructions>
</table>
"""
    return info


def create_prompt_for_intent_classification(previous_queries, user_input):
    user_prompt = f"""Previous conversation history:

{previous_queries}


Current user input:
<user_input>
{user_input}
</user_input>
"""
    return user_prompt


def create_prompts_for_select_columns(tables, previous_queries, user_query):
    user_prompt = ""
    for table_name in tables:
        with open(f"Metadata/{table_name}.json", "r") as f:
            data = json.load(f)

        columns_info = "\n".join([
            f"{col['name']} ({col['type']}): {col['description']}"
            for col in data["columns"]
        ])

        user_prompt += _create_table_and_column_info(data, columns_info)

    user_prompt += f"""

Previous Queries:
{previous_queries}

Natural Language Query:
{user_query}

Your task:
List all columns that would likely be used to build the SQL query, including:
- Columns in SELECT or DISPLAY clauses
- Columns in WHERE filters
- Columns in JOIN, GROUP BY, ORDER BY, or calculations
- Columns for aggregations, comparisons, or conditions

Return only a JSON object in this exact format:
{{
  "table_name1": ["column_name1", "column_name2", ...],
  "table_name2": ["column_name1", ...]
}}

Rules:
- Include all relevant columns that might be referenced.
- Do NOT include explanations, markdown, or SQL.
- The output must be **valid JSON only**.
"""
    return user_prompt



def create_prompt_for_t2sql(selected_columns, previous_queries, user_query):
    user_prompt = ""
    for i in selected_columns.keys():
        with open(f"Metadata/{i}.json", "r") as f:
            data = json.load(f)
        columns_info = "\n".join([
            f"{column['name']} ({column['type']}): {column['description']} / Rules: {column['rules']} / Possible Values: {column['values']} / Usage Flag: {column['used']}"
            for column in data["columns"]
            if column["name"] in selected_columns[i]
        ])
        user_prompt += _create_table_and_column_info(data, columns_info)

    user_prompt += f"""

Previous Queries:
{previous_queries}

Natural Language Query: {user_query}

Please generate an SQL query for the above request."""
    return user_prompt