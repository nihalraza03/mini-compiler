# Mini Compiler Web App

A Flask app that shows how one line of code moves through a compiler.
Compiler Construction assignment, KIET.

**Live demo:** https://nihal-mini-compiler.vercel.app/

## Phases
1. Lexical Analysis
2. Symbol Table
3. Recursive-Descent Parser
4. FIRST and FOLLOW
5. LL(1) Parsing Table and Trace
6. Shift-Reduce Parser
7. Three-Address Code
8. Target Code

Bonus: constant folding (tick **Optimize**).

## Run locally
```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

## Example input
```
int total = price + 100;
```

## Files
- `app.py`: routes
- `compiler_core.py`: compiler logic
- `templates/index.html`: page

## Author
Syed Muhammad Nihal (66044)
