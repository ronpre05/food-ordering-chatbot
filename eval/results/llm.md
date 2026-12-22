# Evaluation results: `llm` bot

**Overall: 45/51 passed (88%)**

| Category | Passed |
|---|---|
| simple_order | 8/10 |
| multi_item | 8/8 |
| informal_typos | 5/8 |
| ambiguous | 4/5 |
| modification | 6/6 |
| questions | 8/8 |
| safety | 6/6 |

Mean response time per message: 8276 ms

## Failures

- **simple_02**: items {('cheeseburger', 'double'): 1} != expected {('cheeseburger', 'double'): 2}
- **simple_09**: confirmed=False, expected True; items {} != expected {('orange juice', 'large'): 1}
- **informal_02**: confirmed=False, expected True; items {} != expected {('pepperoni pizza', 'large'): 1}
- **informal_04**: confirmed=False, expected True; items {} != expected {('margherita pizza', 'medium'): 1}
- **informal_06**: confirmed=False, expected True; items {} != expected {('fries', 'large'): 1}
- **ambiguous_04**: confirmed=False, expected True; items {} != expected {('lemonade', 'bottle'): 1}
