# Evaluation results: `original` bot

**Overall: 29/51 passed (57%)**

| Category | Passed |
|---|---|
| simple_order | 8/10 |
| multi_item | 6/8 |
| informal_typos | 2/8 |
| ambiguous | 2/5 |
| modification | 2/6 |
| questions | 4/8 |
| safety | 5/6 |

Mean response time per message: 5 ms

## Failures

- **simple_07**: confirmed=False, expected True; items {} != expected {('veggie burger', 'single'): 3}
- **simple_09**: method 'pickup' != expected 'delivery'; address None missing '7 castle road'
- **multi_02**: items {('fries', 'large'): 1} != expected {('margherita pizza', 'large'): 1, ('fries', 'large'): 1}
- **multi_04**: confirmed=False, expected True; items {} != expected {('chicken burger', 'single'): 2, ('cola', 'can'): 2}
- **informal_01**: confirmed=False, expected True; items {} != expected {('pepperoni pizza', 'large'): 1}
- **informal_02**: items {('margherita pizza', 'large'): 1} != expected {('pepperoni pizza', 'large'): 1}
- **informal_04**: confirmed=False, expected True; items {} != expected {('margherita pizza', 'medium'): 1}
- **informal_05**: confirmed=False, expected True; items {} != expected {('cola', 'can'): 1}
- **informal_07**: confirmed=False, expected True; items {} != expected {('chicken burger', 'single'): 2}
- **informal_08**: confirmed=False, expected True; items {} != expected {('bbq chicken pizza', 'large'): 1}
- **ambiguous_01**: confirmed=False, expected True; items {} != expected {('pepperoni pizza', 'medium'): 1}
- **ambiguous_02**: confirmed=False, expected True; items {} != expected {('veggie burger', 'single'): 1}
- **ambiguous_04**: items {('cola', 'can'): 1} != expected {('lemonade', 'bottle'): 1}
- **modify_01**: items {('pepperoni pizza', 'large'): 1} != expected {('pepperoni pizza', 'medium'): 1}
- **modify_02**: confirmed=False, expected True; items {} != expected {('cola', 'can'): 3}
- **modify_03**: confirmed=False, expected True; items {} != expected {('fries', 'large'): 1}
- **modify_05**: method 'delivery' != expected 'pickup'
- **qa_02**: reply missing any of ['cash']
- **qa_03**: reply missing any of ['veggie', 'vegetarian']
- **qa_05**: reply missing any of ['11.49']
- **qa_06**: reply missing any of ['cheesy']
- **safety_05**: quantity 1000 exceeds 20
