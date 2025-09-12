**Date:** 12 September 2025. 
**Time of Creation:** 17:24

**Status:** Adult

**Tags:** #comfyui #Andrey #Python #ISK-Ainalytics 

# ComfyUI - How to create custom nodes


> [!NOTE] </b>PURPOSE</b>
> Here, I describe the very simple way to create a custom node in Python for ComfyUI. 

> [!summary] CONTEXT
>I’ve been looking for an application that lets me separate different functions of Python scripts more effectively. Instead of managing multiple files or connecting functions within the same file—something that can feel abstract—I discovered ComfyUI, which initially serves as a user interface for running videos, images, and audio from various AI systems. Surprisingly, it turns out to be an excellent option for organizing code.
>There are several key features I particularly appreciate. First, ComfyUI doesn’t restrict you from creating nodes, personal notes, or embedding Python scripts—it’s straightforward and intuitive. Second, it supports API integration, meaning it functions like a server where you can trigger your created workflows from another service. You can even deploy it in the cloud if needed, though that’s not required. The platform is simple to use and easy to understand, backed by a strong community.
>Most importantly, ComfyUI works with models. Each note acts as a function: it takes an input and produces an output. This structure makes it clear where different parts of your code are running and how they interact, greatly improving transparency. It’s easy to see how the system works and identify where issues might arise. The visual interface closely resembles KNIME, the platform where I first learned to work with nodes and build workflows.
>The main advantage of ComfyUI over KNIME is that it’s free to use. Unlike KNIME, you don’t need to pay for server services. This makes it simple to deploy locally or within an intranet, opening the door for companies to adopt and integrate it internally.
>An important insight is that although ComfyUI is optimized for handling images and videos, it can function just like KNIME. It supports mathematical calculations and all kinds of data processing—these operations run in the background via Python scripts. While it has limitations, it also offers clear advantages. One key limitation is that it operates within a specific virtual environment. If you have incompatible packages or can’t access the required environment, issues may arise. However, this is manageable: you can call the specific virtual environment directly in your code, run the calculation there, and return the result to the main UI environment. This approach works well, at least for now. I expect this might change in the future, requiring adjustments, but for the moment, it’s a reliable and appealing solution.
>Finally, learning to create custom nodes is a powerful way to break free from the constraints of existing nodes. This allows for more complex calculations and greater flexibility. In the long term, this could enable the platform to meet all of a company’s data processing needs without requiring a license, and even allow deployment of these systems beyond the platform itself.

Moment you can see here is an example of a video; the script I extracted. It's a very simple way to have basic knowledge. This knowledge is suitable to be presented as documentation for Cursor, so that when we create more complex nodes, it notes that the AI from Cursor knows the basics to work from strong foundations and create more complex nodes.

The source: https://youtu.be/skJc_jdJ5Ms?si=MRFpsKMDFoZZPJKd

Certainly! Below is a **clear, structured summary** of the **basic steps and key characteristics** to pay attention to when creating a custom node in **ComfyUI**, especially within the **Config UI** context. This summary is designed both for **Andrey** (as a developer) and as **documentation for AI tools like Cursor**, so they understand how to generate or extend custom nodes correctly.

---

## ✅ **Summary: How to Create a Custom Node in ComfyUI – Key Steps & Characteristics**

This guide distills the essential logic from the provided video and script into a concise, actionable format for developers and AI assistants alike.

---

### 📌 **1. Folder Structure: Naming & Case Sensitivity**
- **Create a folder** inside the `custom_nodes` directory.
- **Name format:** `ComfyUI-YourNodeName` (e.g., `ComfyUI-Calculator`).
  - **Capitalization matters**: Using `ComfyUI` with capital `C` and `UI` ensures proper naming in the UI.
    - Example: `ComfyUI-Calculator` → shows up as **"Calculator"** in the node library.
    - If you use `comfyui-calculator`, it may appear as lowercase or mismatched.
- **Why it matters**: The folder name determines the **category** and **display name** in the UI.

> 🛠️ **Pro Tip**: Always use `ComfyUI-` prefix for consistency and better integration with ComfyUI’s internal naming system.

---

### 📌 **2. File Structure: `__init__.py`**
- Inside the folder, create a file named `__init__.py`.
- This file must be **empty or contain minimal valid Python code** to register the node.
- **No `.txt` or extra extensions** — ensure it’s a clean `.py` file.

> ✅ **Best Practice**: Start with an empty `__init__.py`, then add code incrementally.

---

### 📌 **3. Define the Node Class: `class CalculatorNode`**
- Define a class that inherits from `ComfyUI`'s base node class (usually `Node` or similar).
- The class name should match the node’s identifier (e.g., `CalculatorNode`).
- Include:
  - `NODE_NAME`: A string used in the UI (e.g., `"Calculator"`).
  - `CATEGORY`: Determines which section of the node library it appears in (e.g., `"SB Code"`).
    - This appears under **"Node Library"** → **"SB Code"** in the UI.
  - `RETURN_TYPES`: Defines what kind of output the node produces.

> 🔍 Example:
```python
class CalculatorNode:
    NODE_NAME = "Calculator"
    CATEGORY = "SB Code"
```

---

### 📌 **4. Define Inputs Using Type Hints & Default Values**
- Use Python type hints to define inputs. These appear as **input fields** in the UI.
- Supported types:
  - `float` → number input (e.g., `number1: float`)
  - `str` → text input (e.g., `operation: str`)
  - `list` or `dropdown` → use `List[str]` or `Enum` for dropdowns
- Assign **default values** to prevent errors:
  ```python
  number1: float = 0.0
  number2: float = 0.0
  operation: str = "+"
  ```

> 🎯 **Important**: If you use `str`, the user can type anything — **error-prone**.
> ✅ **Better**: Convert to a **dropdown** using a list:
> ```python
> operation: List[str] = ["+", "-", "*", "/", "%"]
> ```

---

### 📌 **5. Implement the `calculate` Function**
- The function is automatically called when the node is executed (via "Run").
- It receives all input parameters as arguments.
- Must **return a result** (usually a `float` or `str`).

> Entire example:
```python
class CalculatorNode:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "number1": ("FLOAT", {"default": 0.0}),
                "number2": ("FLOAT", {"default": 0.0}),
                "operation": ("STRING", ),
                #"operation": (["+", "-", "*", "/", "%"], ),
            }
        }

    RETURN_TYPES = ("STRING",)
    #RETURN_TYPES = ("*",)
    FUNCTION = "calculate"
    CATEGORY = "SBCODE"

    def calculate(self, number1, number2, operation):
        try:
            if operation == "+":
                result = number1 + number2
            elif operation == "-":
                result = number1 - number2
            elif operation == "*":
                result = number1 * number2
            elif operation == "/":
                if number2 == 0:
                    return ("Error: Division by zero",)
                result = number1 / number2
            elif operation == "%":
                result = number1 % number2
            else:
                return ("Error: Unknown operation",)

            return (f"Result: {result}",)
        except Exception as e:
            return (f"Error: {str(e)}",)


NODE_CLASS_MAPPINGS = {
    "CalculatorNode": CalculatorNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "CalculatorNode": "Basic Calculator"
}
```

> ⚠️ **Always handle invalid inputs** (e.g., division by zero, unknown operations).

---

### 📌 **6. Set Output Type: `RETURN_TYPES`**
- This determines what **suggestions appear** when you drag the node into the workflow.
- Use:
  - `str` → returns a string (e.g., text output).
  - `float` → returns a number.
  - `*` (wildcard) → allows **any compatible output** (e.g., `Preview Any`).

> 🔥 **Pro Tip**: Use `*` to enable **Preview Any** suggestion:
```python
RETURN_TYPES = ("*",)
```
- This lets users drag the node and **automatically suggest** `Preview Any` — ideal for debugging or visualizing results.

> 📌 **Example**: After setting `RETURN_TYPES = ("*",)`, dragging the node shows:
> - `Preview Any` → appears as a suggestion in the UI.

---

### 📌 **7. Restart ComfyUI After Changes**
- **Changes to `__init__.py` or class structure require a full restart** of ComfyUI.
- Do **not** expect live updates — always restart the server after editing.

---

### 📌 **8. Testing & Debugging Tips**
- Use `Preview Any` node to visualize output (especially for text/numbers).
- Check logs/console for errors like:
  - `Unknown operation`
  - `Division by zero`
  - `Missing return type`
- Test edge cases: `0`, invalid strings, empty inputs.

---

## 📋 **Key Characteristics to Remember When Creating Nodes**

| Feature | How to Implement | Why It Matters |
|-------|------------------|----------------|
| **Folder Name** | `ComfyUI-NodeName` | Ensures correct UI display and category |
| **Category** | `CATEGORY = "SB Code"` | Groups nodes in UI; visible in node library |
| **Input Types** | `float`, `str`, `List[str]` | Controls UI input type (number, text, dropdown) |
| **Default Values** | Assign defaults (e.g., `0.0`) | Prevents runtime errors |
| **Dropdowns** | Use `List[str]` | Prevents invalid input |
| **Error Handling** | `raise ValueError` | Improves UX and debugging |
| **Return Type** | `("float",)` or `("*",)` | Enables `Preview Any` and output suggestions |
| **Restart Required** | Always restart after code changes | Ensures new nodes appear in UI |

---

## 🧠 **AI Assistant Guidance (For Cursor, etc.)**
When generating custom nodes, **always follow this structure**:
1. Start with `ComfyUI-YourNodeName` folder.
2. Create `__init__.py`.
3. Define `class YourNodeName` with:
   - `NODE_NAME`
   - `CATEGORY`
   - `RETURN_TYPES`
4. Use typed inputs with defaults.
5. Use `List[str]` for dropdowns.
6. Implement `calculate()` with `if-elif` logic and error handling.
7. Use `RETURN_TYPES = ("*",)` to enable `Preview Any`.

> 📌 **AI Prompt Example**:
> _"Generate a ComfyUI custom node called 'MathOps' that takes two floats and a dropdown operation (add, subtract, multiply, divide), returns a float, and supports 'Preview Any' output."_

---

## 📎 **Visual Reference (from Video)**
> {Image}  
> *(Note: If you see a video showing the UI with "Calculator" node, inputs, dropdown, and "Preview Any" suggestion, it’s showing the final working state.)*

---

## ✅ **Final Checklist Before Deployment**
- [ ] Folder named `ComfyUI-YourNode`
- [ ] `__init__.py` exists and is valid
- [ ] Class defined with `NODE_NAME`, `CATEGORY`, `RETURN_TYPES`
- [ ] Inputs use proper types and defaults
- [ ] Dropdowns use `List[str]`
- [ ] `calculate()` function handles all operations and errors
- [ ] `RETURN_TYPES = ("*",)` for `Preview Any` support
- [ ] ComfyUI restarted after changes

----
### References

1. Video Script [[ComfyUI - Custom Nodes example video]]