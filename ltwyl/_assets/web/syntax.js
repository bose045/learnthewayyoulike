const syntaxTrees = {
  python: {
    label: "Python",
    groups: [
      group("lexical", "How Python source text is written and read.", [
        "indentation", "comments", "identifiers", "naming_conventions", "whitespace_rules", "line_continuation",
        "numeric_literals", "string_literals", "multiline_strings", "escape_sequences", "f_strings", "raw_strings",
      ]),
      group("expressions", "Small pieces of code that produce values.", [
        "arithmetic_operators", "comparison_operators", "boolean_operators", "membership_operators",
        "identity_operators", "operator_precedence", "parentheses_grouping", "assignment_expression",
        "ternary_expression", "function_call_expression", "attribute_access", "chained_comparisons",
      ]),
      group("variables_and_assignment", "Names, rebinding, unpacking, and assignment patterns.", [
        "simple_assignment", "multiple_assignment", "unpacking_assignment", "augmented_assignment", "swap_assignment",
        "global_variables", "nonlocal_variables", "constants_by_convention",
      ]),
      group("collections", "Built-in containers and ways to access their values.", [
        "list_literal", "tuple_literal", "dict_literal", "set_literal", "empty_collection_literals", "indexing",
        "negative_indexing", "slicing", "nested_indexing", "membership_test", "mutating_lists", "mutating_dicts",
        "iterating_collections",
      ]),
      group("control_flow", "Syntax for choosing paths and repeating work.", [
        "if_statement", "elif_branch", "else_branch", "nested_conditionals", "for_loop", "while_loop", "loop_else",
        "break_statement", "continue_statement", "pass_statement", "match_statement", "case_patterns",
      ]),
      group("functions", "Reusable behavior, parameters, return values, and call styles.", [
        "function_definition", "return_statement", "implicit_none_return", "positional_parameters",
        "keyword_arguments", "default_parameters", "mutable_default_warning", "args_parameter", "kwargs_parameter",
        "argument_unpacking_star", "argument_unpacking_double_star", "keyword_only_parameters",
        "positional_only_parameters", "nested_functions", "lambda_expression",
      ]),
      group("comprehensions", "Compact syntax for building or streaming derived values.", [
        "list_comprehension", "dict_comprehension", "set_comprehension", "generator_expression",
        "comprehension_if_filter", "nested_comprehension", "comprehension_scope",
      ]),
      group("exceptions", "Syntax for detecting, reporting, and recovering from errors.", [
        "try_except", "multiple_except_blocks", "exception_alias", "else_block", "finally_block",
        "raise_statement", "custom_exception_class", "assert_statement",
      ]),
      group("modules", "Syntax for importing and organizing code across files.", [
        "import_module", "from_import", "import_alias", "star_import_warning", "module_dunder_name",
        "main_guard", "package_imports", "relative_imports",
      ]),
      group("classes", "Object syntax: attributes, methods, inheritance, and Python protocols.", [
        "class_definition", "self_parameter", "init_method", "instance_attributes", "class_attributes",
        "instance_methods", "class_methods", "static_methods", "inheritance", "super_call", "method_override",
        "properties", "dunder_methods", "dataclass_basics",
      ]),
      group("typing", "Optional type syntax for documenting and checking intent.", [
        "variable_annotations", "function_annotations", "return_type_annotations", "list_type", "dict_type",
        "tuple_type", "union_type", "optional_type", "callable_type", "type_alias", "generic_type",
        "protocol_type", "literal_type",
      ]),
      group("advanced", "Power syntax for decorators, context managers, generators, and async code.", [
        "decorators", "decorator_with_arguments", "context_managers", "with_statement", "generator_function",
        "yield_statement", "yield_from", "iterator_protocol", "async_function", "await_expression",
        "async_for", "async_with",
      ]),
    ],
  },
  cpp: {
    label: "C++",
    groups: [
      group("lexical", "How C++ source text, names, namespaces, and preprocessor lines are written.", [
        "comments", "identifiers", "naming_conventions", "numeric_literals", "character_literals",
        "string_literals", "raw_strings", "escape_sequences", "preprocessor_lines", "scope_resolution_operator",
        "namespaces", "using_declaration", "using_namespace_warning",
      ]),
      group("types", "Primitive, inferred, qualified, pointer, reference, and user-defined type syntax.", [
        "int_type", "floating_types", "bool_type", "char_type", "string_type", "auto_type", "void_type",
        "const_qualifier", "constexpr_qualifier", "consteval_qualifier", "decltype", "references",
        "const_references", "pointers", "null_pointer", "type_alias", "enum_type",
      ]),
      group("declarations_and_initialization", "Syntax for declaring names, functions, headers, and initial values.", [
        "variable_declaration", "copy_initialization", "direct_initialization", "brace_initialization",
        "default_initialization", "const_initialization", "multiple_declarations_warning", "function_declaration",
        "function_definition", "forward_declaration", "header_include", "header_guard", "include_pragma_once",
      ]),
      group("expressions", "Operators, calls, casts, and member access expressions.", [
        "arithmetic_operators", "comparison_operators", "logical_operators", "bitwise_operators",
        "assignment_operators", "increment_decrement", "operator_precedence", "ternary_operator",
        "cast_expression", "static_cast", "function_call", "member_access_dot", "member_access_arrow",
      ]),
      group("control_flow", "Syntax for branching, looping, and returning from functions.", [
        "if_statement", "else_statement", "nested_conditionals", "switch_statement", "case_label",
        "default_label", "for_loop", "range_for_loop", "while_loop", "do_while_loop", "break_statement",
        "continue_statement", "return_statement",
      ]),
      group("functions", "Function signatures, argument passing, overloads, recursion, and lambdas.", [
        "return_type", "parameters", "pass_by_value", "pass_by_reference", "pass_by_const_reference",
        "pointer_parameter", "default_arguments", "function_overloading", "inline_function",
        "recursive_function", "lambda_expression", "capture_by_value", "capture_by_reference",
        "trailing_return_type",
      ]),
      group("containers", "Standard containers and the syntax used to access or iterate them.", [
        "std_vector", "vector_indexing", "vector_push_back", "vector_size", "std_array", "std_string",
        "string_indexing", "string_methods", "std_pair", "std_tuple", "std_map", "std_unordered_map",
        "std_set", "std_unordered_set", "container_iteration",
      ]),
      group("memory_and_lifetime", "Object lifetime, ownership, pointers, references, and move semantics.", [
        "stack_object", "heap_allocation", "new_delete", "dangling_pointer_warning", "dangling_reference_warning",
        "object_lifetime", "raii", "unique_ptr", "shared_ptr", "weak_ptr", "move_semantics", "std_move",
        "copy_vs_move",
      ]),
      group("classes", "Class and struct syntax for data, behavior, access, and inheritance.", [
        "struct_definition", "class_definition", "public_access", "private_access", "protected_access",
        "member_variables", "member_functions", "constructor", "default_constructor", "copy_constructor",
        "move_constructor", "destructor", "this_pointer", "inheritance", "virtual_function",
        "override_specifier", "final_specifier", "abstract_class",
      ]),
      group("templates", "Generic programming syntax, constraints, and instantiation.", [
        "function_template", "class_template", "typename_parameter", "non_type_template_parameter",
        "template_specialization", "variadic_template", "concepts", "requires_clause", "auto_template_parameter",
        "dependent_name", "template_instantiation",
      ]),
      group("operators", "Operator meaning, overload declarations, and stream/operator conventions.", [
        "overloadable_operators", "operator_overloading", "equality_operator", "comparison_operator",
        "stream_insertion_operator", "stream_extraction_operator", "subscript_operator", "call_operator",
        "conversion_operator",
      ]),
      group("standard_library", "Common standard library syntax used in beginner and intermediate problems.", [
        "std_cout", "std_cin", "std_endl", "iterators", "begin_end", "std_sort", "std_find",
        "std_count", "std_accumulate", "std_minmax", "std_transform", "ranges_basics",
        "algorithms_with_lambdas",
      ]),
      group("errors_and_exceptions", "Syntax for assertions, exceptions, and error boundaries.", [
        "throw_statement", "try_catch", "exception_type", "std_exception", "noexcept", "assert_macro",
        "compile_error_vs_runtime_error",
      ]),
      group("advanced", "Modern C++ syntax for compile-time logic, modules, forwarding, and coroutines.", [
        "constexpr_function", "static_assert", "structured_bindings", "initializer_list", "perfect_forwarding",
        "forwarding_reference", "modules", "import_statement", "coroutine_basics", "co_await", "co_return",
      ]),
    ],
  },
};

const examples = {
  python: {
    indentation: "if ready:\n    return value",
    f_strings: 'message = f"Hello, {name}!"',
    slicing: "middle = values[1:4]",
    for_loop: "for value in values:\n    total += value",
    function_definition: "def total(values):\n    return sum(values)",
    list_comprehension: "squares = [x * x for x in values]",
    try_except: "try:\n    value = int(text)\nexcept ValueError:\n    value = 0",
    main_guard: 'if __name__ == "__main__":\n    main()',
    class_definition: "class Counter:\n    pass",
    function_annotations: "def add(a: int, b: int) -> int:\n    return a + b",
    with_statement: "with open(path) as file:\n    text = file.read()",
    await_expression: "result = await fetch_data()",
  },
  cpp: {
    namespaces: "std::vector<int> values;",
    const_references: "int sum(const std::vector<int>& values);",
    brace_initialization: "std::vector<int> values{1, 2, 3};",
    static_cast: "double ratio = static_cast<double>(a) / b;",
    range_for_loop: "for (int value : values) {\n    total += value;\n}",
    pass_by_const_reference: "void print(const std::string& text);",
    std_vector: "std::vector<int> values;",
    unique_ptr: "auto item = std::make_unique<Item>();",
    class_definition: "class Counter {\npublic:\n    int value = 0;\n};",
    function_template: "template <typename T>\nT max_value(T a, T b);",
    operator_overloading: "bool operator==(const Item& other) const;",
    std_sort: "std::sort(values.begin(), values.end());",
    try_catch: "try {\n    work();\n} catch (const std::exception& error) {\n}",
    structured_bindings: "auto [key, value] = entry;",
  },
};

const groupGuides = {
  python: {
    lexical: ["Python reads layout as syntax.", "Keep names clear and literals exact; tiny text changes can change meaning."],
    expressions: ["Expressions compute values.", "Use parentheses when precedence is not obvious on first reading."],
    variables_and_assignment: ["Assignment binds a name to a value.", "Remember that names can point to mutable objects, not boxes that copy everything."],
    collections: ["Collections store groups of values.", "Check whether an operation creates a new collection or mutates the existing one."],
    control_flow: ["Control flow decides what runs and how many times.", "Keep each branch or loop responsible for one clear idea."],
    functions: ["Functions package reusable behavior.", "A function's signature tells callers what inputs it accepts."],
    comprehensions: ["Comprehensions build values from an iterable.", "Use them when the expression stays readable in one line."],
    exceptions: ["Exceptions separate normal results from error paths.", "Catch the narrowest error type that you can handle correctly."],
    modules: ["Modules split code across files.", "Imports should make dependencies obvious near the top of the file."],
    classes: ["Classes combine data and behavior.", "Use instance state for values that belong to each object."],
    typing: ["Type hints document intended shapes.", "They help readers and tools, but Python still runs dynamically."],
    advanced: ["Advanced syntax controls execution flow or transforms definitions.", "Use it when it simplifies the caller's code, not just because it is available."],
  },
  cpp: {
    lexical: ["C++ source is compiled from tokens and preprocessor lines.", "Small punctuation changes can alter lookup, scope, or type meaning."],
    types: ["C++ types control storage, operations, and overload resolution.", "Read declarations from the name outward when they get dense."],
    declarations_and_initialization: ["Declarations introduce names and their types.", "Prefer one clear declaration per idea and initialize values before use."],
    expressions: ["Expressions compute values or perform side effects.", "Watch precedence and value categories when expressions grow."],
    control_flow: ["Control flow chooses branches or repeats statements.", "Keep loop bounds and exit conditions visible."],
    functions: ["Functions describe a callable contract.", "Choose parameter passing based on ownership, mutation, and cost."],
    containers: ["Standard containers manage common data layouts.", "Use container member functions instead of manual memory handling."],
    memory_and_lifetime: ["Lifetime determines whether a reference or pointer is still valid.", "Prefer RAII and smart pointers over manual ownership."],
    classes: ["Classes and structs define custom types.", "Make invariants clear through constructors and access control."],
    templates: ["Templates generate code from types or compile-time values.", "Constrain templates when error messages or accepted types matter."],
    operators: ["Operators are syntax for built-in or overloaded operations.", "Overload only when the meaning matches user expectations."],
    standard_library: ["The standard library provides tested building blocks.", "Use algorithms and iterators to express intent directly."],
    errors_and_exceptions: ["Error syntax marks failed assumptions or recoverable failures.", "Separate programmer mistakes from runtime conditions you can handle."],
    advanced: ["Modern C++ syntax can move work to compile time or control low-level behavior.", "Reach for it when it reduces complexity for callers."],
  },
};

const actionHints = [
  [/indentation/, "Use consistent leading spaces to mark which statements belong to the same block."],
  [/comment/, "Use comments to explain why code exists; the compiler or interpreter ignores them."],
  [/identifier|naming/, "Use names made from letters, digits, and underscores that communicate intent."],
  [/literal/, "Write a value directly in source code, such as a number, string, character, list, or boolean."],
  [/string|f_strings|raw_strings/, "Represent text carefully, choosing interpolation, escaping, or raw text when needed."],
  [/operator|arithmetic|comparison|logical|boolean|bitwise/, "Combine values with an operator and check the result type you expect."],
  [/precedence|parentheses/, "Control evaluation order so readers do not need to memorize precedence rules."],
  [/assignment|initialization/, "Create or update a named value, paying attention to whether data is copied, referenced, or mutated."],
  [/unpacking|structured_bindings/, "Split a grouped value into separate names in one concise statement."],
  [/list|vector|array|tuple|pair|set|map|dict|container/, "Store related values in a container and choose access patterns that match the data shape."],
  [/indexing|subscript/, "Access one element by position or key and remember the valid range of indices."],
  [/slicing/, "Select a subsequence with start, stop, and optional step values."],
  [/if|elif|else|switch|case|default|condition/, "Run different code depending on a condition."],
  [/for_loop|range_for|while|do_while|loop/, "Repeat code while keeping the loop variable, bounds, and update easy to inspect."],
  [/break|continue/, "Change loop flow deliberately: stop the loop or skip to its next iteration."],
  [/function|parameter|argument|return|recursive|lambda/, "Define callable behavior with clear inputs and an explicit result."],
  [/reference|pointer|move|lifetime|raii|unique_ptr|shared_ptr|weak_ptr/, "Track who owns data and whether an address or reference remains valid."],
  [/class|struct|self|this|constructor|destructor|method|attribute|inheritance|virtual|override/, "Group state and behavior into a type with clear responsibilities."],
  [/template|typename|concepts|requires/, "Write generic code that works across types while preserving compile-time checks."],
  [/import|module|include|namespace|using/, "Bring names from another file or namespace into the current code."],
  [/try|catch|except|raise|throw|exception|assert|noexcept/, "Mark assumptions and handle error paths without hiding unrelated failures."],
  [/annotation|type|generic|protocol|callable|optional|union|literal/, "Document the expected shape of a value so tools and readers can reason about it."],
  [/decorator|context|generator|yield|async|await|coroutine/, "Use control-flow syntax that changes when code runs or how resources are managed."],
  [/std_|iterator|ranges|algorithm|sort|find|count|accumulate|transform|minmax/, "Use standard library facilities to express common operations directly."],
];

const mistakeHints = [
  [/indentation/, "mixing tabs and spaces or indenting a line into the wrong block"],
  [/mutable_default/, "sharing one mutable default value across calls"],
  [/indexing|subscript/, "forgetting zero-based indexing or reading past the end"],
  [/slicing/, "treating the stop index as inclusive"],
  [/loop|for_loop|while/, "forgetting to update loop state or using the wrong boundary"],
  [/assignment|reference|pointer|move|lifetime/, "assuming a copy happened when the code actually shares or moves data"],
  [/import|include|namespace|using/, "bringing in more names than needed and making lookup unclear"],
  [/exception|catch|except|try|throw|raise/, "catching too broadly and hiding the real failure"],
  [/template|concept|requires/, "letting errors appear far from the code that caused them"],
  [/class|constructor|destructor|inheritance|virtual/, "creating objects that can enter invalid states"],
  [/operator/, "relying on precedence that readers may misread"],
];

const rememberHints = [
  [/indentation/, "All lines in the same block must line up exactly."],
  [/comment/, "Comments should explain intent, assumptions, or non-obvious constraints."],
  [/identifier|naming/, "A good name lowers the amount of explanation the surrounding code needs."],
  [/whitespace/, "Whitespace is mostly style, but indentation is syntax."],
  [/line_continuation/, "Parenthesized continuation is usually clearer than a trailing backslash."],
  [/numeric_literal/, "Underscores in numbers are ignored by Python and help humans read large values."],
  [/string|escape|raw_strings|f_strings/, "Choose the string form that minimizes escaping and makes substitutions obvious."],
  [/arithmetic/, "Check whether you need true division, floor division, or remainder."],
  [/comparison|chained/, "Comparison expressions return booleans and can be used directly in if statements."],
  [/boolean/, "Short-circuiting can protect code on the right side from running."],
  [/membership/, "Dictionary membership checks keys, not values."],
  [/identity/, "Use identity checks for None and equality checks for normal values."],
  [/precedence|parentheses/, "Parentheses are cheap documentation when operator order is not obvious."],
  [/assignment_expression/, "Use := only when it removes duplication without hiding the main condition."],
  [/ternary/, "Keep conditional expressions short; use if/else blocks for multi-step decisions."],
  [/function_call|attribute/, "The object before the dot decides which attribute or method is looked up."],
  [/simple_assignment|multiple_assignment|unpacking|swap_assignment/, "Assignment binds names; it does not freeze the value's type or copy every object."],
  [/augmented_assignment/, "With mutable objects, augmented assignment may update the object in place."],
  [/global|nonlocal/, "Reach outside local scope only when a smaller data flow would be harder to read."],
  [/constants/, "UPPER_CASE is a promise to readers, not runtime enforcement."],
  [/list_literal|tuple_literal|dict_literal|set_literal|empty_collection/, "Pick the collection whose ordering, uniqueness, and lookup behavior match the task."],
  [/indexing|negative_indexing|nested_indexing/, "Python indices start at 0, and negative indices start from the end."],
  [/slicing/, "Slicing excludes the stop index and returns a new sequence-like result."],
  [/mutating_lists|mutating_dicts/, "Mutation changes the existing object, so other references can observe it."],
  [/iterating_collections/, "Use .items() when you need both dictionary keys and values."],
  [/if_statement|elif|else|nested_conditionals/, "Put the most specific or most important branch where readers will see it first."],
  [/for_loop/, "Use for when you know the iterable you want to consume."],
  [/while_loop/, "Use while when repetition depends on a changing condition."],
  [/loop_else/, "Loop else means no break happened, not that the loop condition was false once."],
  [/break|continue/, "These affect only the nearest enclosing loop."],
  [/pass/, "pass is temporary scaffolding; replace it when real behavior is known."],
  [/match|case/, "Pattern order matters because the first matching case wins."],
  [/function_definition/, "The function body does not run until the function is called."],
  [/return|implicit_none/, "Every Python function returns something; without return, that value is None."],
  [/positional_parameters|keyword_arguments|default_parameters/, "The function signature is the contract callers must follow."],
  [/mutable_default/, "Use None as the default, then create the mutable object inside the function."],
  [/args|kwargs|unpacking_star|double_star/, "Packing collects many arguments; unpacking spreads a collection into arguments."],
  [/keyword_only|positional_only/, "Use parameter markers to make the intended call style explicit."],
  [/nested_functions/, "Nested functions are useful when the helper belongs only to the outer function."],
  [/lambda/, "A lambda should be simple enough to understand at a glance."],
  [/comprehension/, "Comprehensions are best when the transform and optional filter stay readable."],
  [/generator_expression/, "Generators are lazy, so they are useful for streaming into functions like sum or any."],
  [/try_except|multiple_except|exception_alias/, "Catch the narrowest exception type you can actually handle."],
  [/else_block/, "Exception else keeps success-only logic out of the try block."],
  [/finally/, "finally is for cleanup that must happen regardless of success or failure."],
  [/raise|custom_exception/, "Raise errors near the invalid condition, with a message the caller can act on."],
  [/assert/, "Assertions are for programmer assumptions and tests, not user-facing validation."],
  [/import_module|from_import|import_alias/, "Imports should make the dependency and name source easy to trace."],
  [/star_import/, "Explicit imports make later code easier to search and review."],
  [/dunder_name|main_guard/, "The main guard separates reusable module code from script behavior."],
  [/package_imports|relative_imports/, "Package imports depend on running code as part of a package, not as a loose file."],
  [/class_definition/, "A class introduces a new type; instances hold the actual data."],
  [/self_parameter/, "self is just the conventional name for the current instance."],
  [/init_method|instance_attributes/, "Initialize all required instance attributes before methods depend on them."],
  [/class_attributes/, "Class attributes are shared unless shadowed on an instance."],
  [/instance_methods|class_methods|static_methods/, "Choose the method type based on whether it needs an instance, the class, or neither."],
  [/inheritance|super_call|method_override/, "Inheritance works best when the child really is a specialized version of the parent."],
  [/properties/, "Use properties when attribute-style access should compute or validate something."],
  [/dunder_methods/, "Dunder methods let your objects participate in normal Python operations."],
  [/dataclass/, "Dataclasses are strongest for small data containers with little custom behavior."],
  [/annotation|list_type|dict_type|tuple_type|union_type|optional_type|callable_type|alias|generic|protocol|literal/, "Type hints guide tools and readers, but Python still runs dynamically."],
  [/decorator/, "A decorator replaces the decorated object with the decorator's return value."],
  [/context|with_statement/, "A context manager centralizes setup and cleanup around a block."],
  [/generator|yield|iterator/, "Generators produce values over time instead of building the whole result at once."],
  [/async|await|async_for|async_with/, "Async syntax describes cooperative waiting; it needs an event loop to run."],
];

let activeLanguage = "python";
let activeGroupIndex = 0;
let activeTutorContext = null;
let activeTutorHistory = [];
let activeTutorStarted = false;

const topicButtons = document.querySelector("#topic-buttons");
const languageLabel = document.querySelector("#language-label");
const topicTitle = document.querySelector("#topic-title");
const topicSummary = document.querySelector("#topic-summary");
const tutorialList = document.querySelector("#tutorial-list");
const pythonTab = document.querySelector("#python-tab");
const cppTab = document.querySelector("#cpp-tab");
const practiceLab = document.querySelector("#practice-lab");
const practiceMeta = document.querySelector("#practice-meta");
const practiceTitle = document.querySelector("#practice-title");
const practicePrompt = document.querySelector("#practice-prompt");
const practiceEditor = document.querySelector("#practice-editor");
const practiceReset = document.querySelector("#practice-reset");
const practiceClose = document.querySelector("#practice-close");
const tutorLab = document.querySelector("#tutor-lab");
const tutorMeta = document.querySelector("#tutor-meta");
const tutorTitle = document.querySelector("#tutor-title");
const tutorContext = document.querySelector("#tutor-context");
const tutorProvider = document.querySelector("#tutor-provider");
const tutorModel = document.querySelector("#tutor-model");
const tutorEndpoint = document.querySelector("#tutor-endpoint");
const tutorOpenrouterKey = document.querySelector("#tutor-openrouter-key");
const tutorOpenrouterModel = document.querySelector("#tutor-openrouter-model");
const tutorQuestion = document.querySelector("#tutor-question");
const tutorAsk = document.querySelector("#tutor-ask");
const tutorClearPrompt = document.querySelector("#tutor-clear-prompt");
const tutorSaveChat = document.querySelector("#tutor-save-chat");
const tutorSaveSettings = document.querySelector("#tutor-save-settings");
const tutorScanModels = document.querySelector("#tutor-scan-models");
const tutorScanResults = document.querySelector("#tutor-scan-results");
const tutorAnswer = document.querySelector("#tutor-answer");
const tutorClose = document.querySelector("#tutor-close");

pythonTab.addEventListener("click", () => switchLanguage("python"));
cppTab.addEventListener("click", () => switchLanguage("cpp"));
practiceReset.addEventListener("click", () => {
  const data = practiceEditor.dataset;
  practiceEditor.value = practiceStarter(data.language, data.groupId, data.conceptId);
});
practiceClose.addEventListener("click", () => practiceLab.classList.add("hidden"));
tutorClose.addEventListener("click", () => tutorLab.classList.add("hidden"));
tutorAsk.addEventListener("click", askTutor);
tutorClearPrompt.addEventListener("click", clearTutorPrompt);
tutorSaveChat.addEventListener("click", saveTutorChat);
tutorSaveSettings.addEventListener("click", saveTutorSettings);
tutorScanModels.addEventListener("click", scanTutorModels);
tutorProvider.addEventListener("change", updateTutorMode);

function group(id, summary, concepts) {
  return { id, title: titleize(id), summary, concepts };
}

function switchLanguage(language) {
  activeLanguage = language;
  activeGroupIndex = 0;
  pythonTab.classList.toggle("active", language === "python");
  cppTab.classList.toggle("active", language === "cpp");
  renderTopics();
  renderGroup();
}

function renderTopics() {
  const tree = syntaxTrees[activeLanguage];
  topicButtons.innerHTML = "";
  tree.groups.forEach((item, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = index === activeGroupIndex ? "active" : "";
    button.innerHTML = `<strong>${escapeHtml(item.title)}</strong><span>${item.concepts.length} tutorials</span>`;
    button.addEventListener("click", () => {
      activeGroupIndex = index;
      renderTopics();
      renderGroup();
    });
    topicButtons.append(button);
  });
}

function renderGroup() {
  const tree = syntaxTrees[activeLanguage];
  const item = tree.groups[activeGroupIndex];
  languageLabel.textContent = `${tree.label} syntax tree`;
  topicTitle.textContent = item.title;
  topicSummary.textContent = item.summary;
  tutorialList.innerHTML = "";
  item.concepts.forEach((conceptId) => {
    tutorialList.append(tutorialCard(activeLanguage, item, conceptId));
  });
}

function tutorialCard(language, groupItem, conceptId) {
  const article = document.createElement("article");
  article.className = "tutorial-card";
  const title = titleize(conceptId);
  const authored = authoredTutorial(language, conceptId);
  const example = authored?.example || examples[language][conceptId] || defaultExample(language, groupItem.id, conceptId);
  const tutorial = tutorialNotes(language, groupItem, conceptId, title);
  article.innerHTML = `
    <div>
      <p class="meta">${escapeHtml(language)}.${escapeHtml(groupItem.id)}.${escapeHtml(conceptId)}</p>
      <h3>${escapeHtml(title)}</h3>
    </div>
    <p>${escapeHtml(tutorial.what)}</p>
    <ul class="tutorial-notes">
      <li>${escapeHtml(tutorial.remember)}</li>
      <li>${escapeHtml(tutorial.avoid)}</li>
    </ul>
    <pre>${escapeHtml(example)}</pre>
    <div class="card-actions">
      <button class="practice-button" type="button">Practice</button>
      <button class="tutor-button" type="button">Ask Tutor</button>
      <button class="history-button" type="button">Chat History</button>
    </div>
  `;
  article.querySelector(".practice-button").addEventListener("click", () => {
    openPractice(language, groupItem, conceptId, title);
  });
  article.querySelector(".tutor-button").addEventListener("click", () => {
    openTutor(language, groupItem, conceptId, title, tutorial.what, example, false);
  });
  article.querySelector(".history-button").addEventListener("click", () => {
    openTutor(language, groupItem, conceptId, title, tutorial.what, example, true);
  });
  return article;
}

function tutorialNotes(language, groupItem, conceptId, title) {
  const authored = authoredTutorial(language, conceptId);
  if (authored) {
    return {
      what: authored.text,
      remember: conceptRemember(conceptId),
      avoid: `Avoid ${conceptMistake(conceptId)}.`,
    };
  }
  const guides = groupGuides[language][groupItem.id];
  const action = conceptAction(conceptId);
  return {
    what: `${title}: ${action}`,
    remember: guides[0],
    avoid: `Avoid ${conceptMistake(conceptId)}.`,
  };
}

function conceptRemember(conceptId) {
  for (const [pattern, text] of rememberHints) {
    if (pattern.test(conceptId)) return text;
  }
  return "Use this syntax in the smallest clear example first, then combine it with larger problem logic.";
}

function authoredTutorial(language, conceptId) {
  return globalThis.syntaxTutorials?.[language]?.[conceptId] || null;
}

function conceptAction(conceptId) {
  for (const [pattern, text] of actionHints) {
    if (pattern.test(conceptId)) return text;
  }
  return "Recognize the spelling and punctuation for this construct, then use it in the smallest example you can write.";
}

function conceptMistake(conceptId) {
  for (const [pattern, text] of mistakeHints) {
    if (pattern.test(conceptId)) return text;
  }
  return "using the syntax before you can explain what value, name, or control path it creates";
}

function openPractice(language, groupItem, conceptId, title) {
  practiceLab.classList.remove("hidden");
  practiceMeta.textContent = `${syntaxTrees[language].label} practice - ${groupItem.title}`;
  practiceTitle.textContent = title;
  practicePrompt.textContent = practicePromptText(language, groupItem.id, conceptId, title);
  practiceEditor.dataset.language = language;
  practiceEditor.dataset.groupId = groupItem.id;
  practiceEditor.dataset.conceptId = conceptId;
  practiceEditor.value = practiceStarter(language, groupItem.id, conceptId);
  practiceLab.scrollIntoView({ behavior: "smooth", block: "start" });
  practiceEditor.focus();
}

function practicePromptText(language, groupId, conceptId, title) {
  const action = language === "python" ? "Write a tiny function" : "Write a tiny compilable function";
  if (/comment|naming|identifier|literal|string|indentation/.test(conceptId)) {
    return `Refresh ${title.toLowerCase()} by writing 3-5 lines that show the syntax clearly.`;
  }
  if (/assert|exception|try|catch|except|throw|raise/.test(conceptId)) {
    return `Use ${title.toLowerCase()} to handle or check one small failure case.`;
  }
  if (/class|struct|constructor|method|attribute|inheritance/.test(conceptId)) {
    return `Create a tiny type that demonstrates ${title.toLowerCase()} with one value or method.`;
  }
  if (/template|generic|concept|requires/.test(conceptId)) {
    return `Create a minimal generic example using ${title.toLowerCase()} and one concrete call.`;
  }
  return `${action} that uses ${title.toLowerCase()} once, then add one assert-style check or expected result comment.`;
}

function practiceStarter(language, groupId, conceptId) {
  if (language === "python") {
    if (/class|self|init|method|attribute|inheritance|property|dunder|dataclass/.test(conceptId)) {
      return "class Example:\n    def __init__(self, value):\n        self.value = value\n\nitem = Example(3)\nassert item.value == 3\n";
    }
    if (/try|except|raise|assert|exception/.test(conceptId)) {
      return "def parse_count(text):\n    try:\n        return int(text)\n    except ValueError:\n        return 0\n\nassert parse_count(\"4\") == 4\n";
    }
    if (/comprehension|generator/.test(conceptId)) {
      return "def keep_even(values):\n    return [value for value in values if value % 2 == 0]\n\nassert keep_even([1, 2, 3, 4]) == [2, 4]\n";
    }
    if (/async|await/.test(conceptId)) {
      return "async def load_value():\n    return 1\n\n# In real code, call this from an event loop and await the result.\n";
    }
    return "def practice(value):\n    result = value\n    return result\n\nassert practice(3) == 3\n";
  }
  if (/class|struct|constructor|destructor|inheritance|virtual|override|this/.test(conceptId)) {
    return "#include <cassert>\n\nstruct Example {\n    int value;\n};\n\nint main() {\n    Example item{3};\n    assert(item.value == 3);\n}\n";
  }
  if (/template|concept|requires/.test(conceptId)) {
    return "#include <cassert>\n\ntemplate <typename T>\nT identity(T value) {\n    return value;\n}\n\nint main() {\n    assert(identity(3) == 3);\n}\n";
  }
  if (/vector|array|map|set|string|container|iterator|algorithm|sort|find|count|accumulate|transform/.test(conceptId)) {
    return "#include <algorithm>\n#include <cassert>\n#include <vector>\n\nint main() {\n    std::vector<int> values{3, 1, 2};\n    std::sort(values.begin(), values.end());\n    assert(values[0] == 1);\n}\n";
  }
  return "#include <cassert>\n\nint practice(int value) {\n    int result = value;\n    return result;\n}\n\nint main() {\n    assert(practice(3) == 3);\n}\n";
}

async function openTutor(language, groupItem, conceptId, title, tutorial, example, loadHistory = false) {
  activeTutorContext = { language, group: groupItem.id, concept: conceptId, title, tutorial, example };
  activeTutorHistory = loadHistory ? loadSavedTutorChat(activeTutorContext) : [];
  activeTutorStarted = activeTutorHistory.length > 0;
  tutorLab.classList.remove("hidden");
  tutorMeta.textContent = `${syntaxTrees[language].label} tutor - ${groupItem.title}`;
  tutorTitle.textContent = title;
  tutorContext.textContent = tutorial;
  tutorQuestion.value = "";
  tutorAnswer.dataset.prompt = "";
  await loadTutorConfig();
  if (activeTutorStarted) {
    renderTutorTranscript("Loaded saved chat history for this card.");
    tutorQuestion.placeholder = "Reply to the saved chat here, then click Send.";
  } else {
    await prepareInitialTutorPrompt();
  }
  updateTutorMode();
  tutorLab.scrollIntoView({ behavior: "smooth", block: "start" });
  tutorQuestion.focus();
}

async function prepareInitialTutorPrompt() {
  try {
    const payload = await tutorPayload("prompt");
    tutorQuestion.value = payload.prompt || "";
    tutorAnswer.dataset.prompt = payload.prompt || "";
    renderTutorTranscript("Edit the prepared prompt above, choose a provider/model, then click Ask.");
  } catch (error) {
    tutorQuestion.value = fallbackTutorPrompt();
    tutorAnswer.dataset.prompt = tutorQuestion.value;
    renderTutorTranscript("Prepared prompt locally because the tutor API was not available.");
  }
}

async function loadTutorConfig() {
  try {
    const response = await fetch("/api/tutor/config");
    const config = await response.json();
    tutorEndpoint.value = config.local?.endpoint || tutorEndpoint.value;
    tutorModel.value = config.local?.model || tutorModel.value;
    tutorOpenrouterModel.value = config.openrouter?.model || tutorOpenrouterModel.value;
    tutorOpenrouterKey.placeholder = config.openrouter?.has_api_key ? "saved key present; enter a new key to replace" : "stored locally on this machine";
  } catch {
    tutorAnswer.textContent = "Tutor config could not be loaded. Check the provider settings or use Scan Models.";
  }
}

async function askTutor() {
  if (!activeTutorContext) return;
  const learnerText = tutorQuestion.value.trim();
  if (!learnerText) {
    renderTutorTranscript("Type a prompt or question before asking the tutor.");
    return;
  }
  tutorAsk.disabled = true;
  tutorAnswer.textContent = activeTutorStarted ? "Sending..." : "Starting chat...";
  try {
    const payload = await tutorPayload(null, activeTutorStarted ? "" : learnerText);
    activeTutorHistory.push({ role: "user", content: learnerText });
      if (payload.answer) {
        activeTutorHistory.push({ role: "assistant", content: payload.answer });
      }
      activeTutorStarted = true;
      saveTutorChat(false);
      renderTutorTranscript(payload.error || "No answer returned. Check the selected provider, endpoint, and model.");
    tutorQuestion.value = "";
    tutorQuestion.placeholder = "Reply to the tutor here, then click Send.";
    tutorAnswer.dataset.prompt = payload.prompt || "";
  } catch (error) {
    renderTutorTranscript(error.message);
  } finally {
    tutorAsk.disabled = false;
    updateTutorMode();
  }
}

function clearTutorPrompt() {
  tutorQuestion.value = "";
  tutorQuestion.focus();
  renderTutorTranscript(activeTutorStarted ? "" : "Prompt cleared. Type your own question or prompt before asking.");
}

function saveTutorChat(showMessage = true) {
  if (!activeTutorContext) return;
  localStorage.setItem(chatStorageKey(activeTutorContext), JSON.stringify(activeTutorHistory));
  if (showMessage) {
    renderTutorTranscript(activeTutorHistory.length ? "Chat history saved for this card." : "No chat messages yet. Start a chat before saving history.");
  }
}

async function tutorPayload(forceProvider, promptOverride = "") {
  const response = await fetch("/api/tutor", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...activeTutorContext,
      provider: forceProvider || tutorProvider.value,
      model: tutorProvider.value === "openrouter" ? tutorOpenrouterModel.value : tutorModel.value,
      endpoint: tutorEndpoint.value,
      question: activeTutorStarted ? tutorQuestion.value : "",
      history: activeTutorHistory,
      prompt_override: promptOverride,
    }),
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "Tutor request failed");
  return payload;
}

function updateTutorMode() {
  tutorAsk.textContent = activeTutorStarted ? "Send" : "Ask";
  tutorModel.disabled = tutorProvider.value !== "local";
  tutorEndpoint.disabled = tutorProvider.value !== "local";
  tutorOpenrouterKey.disabled = tutorProvider.value !== "openrouter";
  tutorOpenrouterModel.disabled = tutorProvider.value !== "openrouter";
  if (tutorProvider.value === "local") {
    renderTutorTranscript(activeTutorHistory.length ? "" : "Local mode will send the editable prompt above to your OpenAI-compatible endpoint.");
  } else {
    renderTutorTranscript(activeTutorHistory.length ? "" : "OpenRouter mode will send the editable prompt above using the saved API key and model.");
  }
}

function renderTutorTranscript(fallback = "") {
  if (!activeTutorHistory.length) {
    tutorAnswer.textContent = fallback;
    return;
  }
  const transcript = activeTutorHistory
    .map((message, index) => `${message.role === "user" ? "You" : "Tutor"}:\n${visibleTutorMessage(message, index)}`)
    .join("\n\n");
  tutorAnswer.textContent = fallback ? `${transcript}\n\n${fallback}` : transcript;
}

function visibleTutorMessage(message, index) {
  if (index === 0 && message.role === "user" && message.content.length > 700) {
    return "[edited initial tutor prompt]";
  }
  return message.content;
}

function fallbackTutorPrompt() {
  if (!activeTutorContext) return "";
  return [
    "You are a patient programming tutor inside a local coding practice app.",
    "Use the syntax card below as context. Start by asking one concise question about what the learner wants to understand unless the learner already asks a specific question.",
    "",
    `Language: ${activeTutorContext.language}`,
    `Topic path: ${activeTutorContext.language}.${activeTutorContext.group}.${activeTutorContext.concept}`,
    `Title: ${activeTutorContext.title}`,
    "",
    `Tutorial card:\n${activeTutorContext.tutorial}`,
    "",
    `Implementation example:\n${activeTutorContext.example}`,
    "",
    "Learner request:\nplease further explain this concept with a short coding example and end with a short conceptual question for me on this topic",
  ].join("\n");
}

function chatStorageKey(context) {
  return `ltwyl.syntaxTutor.${context.language}.${context.group}.${context.concept}`;
}

function loadSavedTutorChat(context) {
  try {
    const raw = localStorage.getItem(chatStorageKey(context));
    const parsed = JSON.parse(raw || "[]");
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((message) => message && ["user", "assistant"].includes(message.role) && message.content)
      .map((message) => ({ role: message.role, content: String(message.content) }));
  } catch {
    return [];
  }
}

async function saveTutorSettings() {
  tutorSaveSettings.disabled = true;
  tutorAnswer.textContent = "Saving tutor settings...";
  try {
    const response = await fetch("/api/tutor/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        local_endpoint: tutorEndpoint.value,
        local_model: tutorModel.value,
        openrouter_api_key: tutorOpenrouterKey.value,
        openrouter_model: tutorOpenrouterModel.value,
      }),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Could not save tutor settings");
    tutorOpenrouterKey.value = "";
    tutorOpenrouterKey.placeholder = payload.openrouter?.has_api_key ? "saved key present; enter a new key to replace" : "stored locally on this machine";
    tutorAnswer.textContent = "Tutor settings saved locally in .ltwyl/tutor_settings.json.";
  } catch (error) {
    tutorAnswer.textContent = error.message;
  } finally {
    tutorSaveSettings.disabled = false;
  }
}

async function scanTutorModels() {
  tutorScanModels.disabled = true;
  tutorScanResults.classList.remove("hidden");
  tutorScanResults.textContent = "Scanning common local endpoints...";
  try {
    const response = await fetch("/api/tutor/scan", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Could not scan tutor models");
    renderScanResults(payload);
  } catch (error) {
    tutorScanResults.textContent = error.message;
  } finally {
    tutorScanModels.disabled = false;
  }
}

function renderScanResults(payload) {
  const available = (payload.local || []).filter((item) => item.available && item.models.length);
  const openrouter = payload.openrouter?.available ? payload.openrouter.models || [] : [];
  const pieces = [];
  if (available.length) {
    pieces.push(`<h3>Local models found</h3>`);
    for (const item of available) {
      pieces.push(`<p class="meta">${escapeHtml(item.chat_endpoint)}</p>`);
      pieces.push(`<div class="model-pills">${item.models.map((model) => `<button type="button" data-endpoint="${escapeHtml(item.chat_endpoint)}" data-model="${escapeHtml(model)}" data-provider="local">${escapeHtml(model)}</button>`).join("")}</div>`);
    }
  } else {
    pieces.push(`<p>No local OpenAI-compatible models found on common endpoints.</p>`);
  }
  if (openrouter.length) {
    pieces.push(`<h3>OpenRouter models</h3>`);
    pieces.push(`<div class="model-pills">${openrouter.slice(0, 80).map((model) => `<button type="button" data-model="${escapeHtml(model)}" data-provider="openrouter">${escapeHtml(model)}</button>`).join("")}</div>`);
  } else if (payload.openrouter?.configured) {
    pieces.push(`<p class="meta">OpenRouter scan did not return models. Check the saved key or network access.</p>`);
  }
  tutorScanResults.innerHTML = pieces.join("");
  tutorScanResults.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      tutorProvider.value = button.dataset.provider;
      if (button.dataset.provider === "local") {
        tutorEndpoint.value = button.dataset.endpoint;
        tutorModel.value = button.dataset.model;
      } else {
        tutorOpenrouterModel.value = button.dataset.model;
      }
      updateTutorMode();
      tutorAnswer.textContent = "Model selected. Click Save Settings to persist it.";
    });
  });
}

function defaultExample(language, groupId, conceptId) {
  if (language === "python") {
    if (groupId === "control_flow") return "if condition:\n    return value";
    if (groupId === "functions") return "def example(value):\n    return value";
    if (groupId === "collections") return "values = [1, 2, 3]";
    if (groupId === "classes") return "class Example:\n    pass";
    return `# ${titleize(conceptId)}`;
  }
  if (groupId === "control_flow") return "if (condition) {\n    return value;\n}";
  if (groupId === "functions") return "int example(int value) {\n    return value;\n}";
  if (groupId === "containers") return "std::vector<int> values{1, 2, 3};";
  if (groupId === "classes") return "struct Example {\n    int value = 0;\n};";
  return `// ${titleize(conceptId)}`;
}

function titleize(value) {
  return value
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

renderTopics();
renderGroup();
