# All about *MCP* 

```mermaid
---
title: "Figure 1 MCP Server, and Client"
---
flowchart LR
    U(["👤 User"]) <--> H

    subgraph H["MCP Host (AI app, e.g. Claude Desktop or an IDE)"]
        direction TB
        L["🧠 LLM"]
        C1["MCP Client 1"]
        C2["MCP Client 2"]
        L <--> C1
        L <--> C2
    end

    C1 <-->|"JSON-RPC over stdio"| S1
    C2 <-->|"JSON-RPC over Streamable HTTP"| S2

    subgraph S1["Local MCP Server"]
        P1["🔧 Tools<br/>📄 Resources<br/>💬 Prompts"]
    end

    subgraph S2["Remote MCP Server"]
        P2["🔧 Tools<br/>📄 Resources<br/>💬 Prompts"]
    end

    S1 <--> D1[("Files / Database")]
    S2 <--> D2[("External APIs / SaaS")]
```
<hr>

### What happens in a singe execution request. 
```mermaid
---
title: "Figure 2 Single request between MCP Client, Server"
---
sequenceDiagram
    actor U as User
    participant H as Host + Client
    participant L as LLM
    participant S as MCP Server

    H->>S: List available tools
    S-->>H: Tool names and input schemas
    U->>H: Ask a question
    H->>L: Question + tool list
    L-->>H: Request a tool call
    H->>S: Call the tool
    S-->>H: Tool result
    H->>L: Send result
    L-->>H: Final answer
    H-->>U: Show answer
```

<hr>

## **MCP Server**
- *MCP Server* provide **tool definitions** and **schemas** for third party services instead of us having to define them manually for code integration. 

## **MCP Clients**
- *MCP Clients* act as communication bridge between our servers, and the *MCP server*. 
    - ### **Transport Agnostic Communication**
        - The client, and the server can communicate with each-other over different protocols. 

        ```mermaid
        ---
        title: "Figure 3: MCP is transport agnostic"
        ---
        flowchart TB
            C["MCP Client"]

            subgraph D["Data Layer (stays the same)"]
                M["JSON-RPC 2.0 messages<br/>Tools, Resources, Prompts"]
            end

            subgraph T["Transport Layer (swappable)"]
                direction LR
                T1["stdio<br/>local subprocess"]
                T2["Streamable HTTP<br/>remote, over the network"]
                T3["Custom transport<br/>e.g. WebSocket, gRPC"]
            end

            S["MCP Server"]

            C <--> M
            M <--> T1
            M <--> T2
            M <--> T3
            T1 <--> S
            T2 <--> S
            T3 <--> S
        ```
            
        - Most common setup involves *MCP Client, Server* on a single machine communicating over standard **stdio**, however, they can also be connected over. 
            - **HTTP**
            - **WebSockets**
            - **Other Network Protocols** 


## **MCP Message Types** 

```mermaid
---
title: "Figure 4: MCP tool discovery and execution"
---
sequenceDiagram
    actor U as User
    participant L as LLM
    participant C as Host + MCP Client
    participant S as MCP Server

    Note over C,S: 1. List of tools
    C->>S: tools/list
    S-->>C: name, description, inputSchema

    U->>C: "What's the weather in Delhi?"
    C->>L: User question + list of tools

    Note over C,S: 2. Tool request
    L-->>C: Wants get_weather(city="Delhi")
    C->>S: tools/call (name, arguments)

    Note over C,S: 3. Tool result
    S-->>C: content, isError
    C->>L: Tool result
    L-->>C: Final answer
    C-->>U: "It's 18°C in Delhi"
```
