import {
    Background,
    Edge,
    Controls,
    MiniMap,
    ReactFlow
} from "@xyflow/react";
import '@xyflow/react/dist/style.css';
import ObjectNode from "./ReactFlowNode/ObjectNode";

export default function Diagram() {

    const nodeTypes = {
        objectNode: ObjectNode,
    };

    const defaultNodes = [
        {
            id: "1",
            position: { x: 0, y: 0 },
            type: "objectNode",
            data: {
                label: "Products",
                columns: [
                    { title: "id", type: "uuid" },
                    { title: "name", type: "varchar" },
                    { title: "description", type: "varchar" },
                    { title: "warehouse_id", type: "uuid" },
                    { title: "supplier_id", type: "uuid" },
                    { title: "price", type: "money" },
                    { title: "quantity", type: "int4" },
                ],
            },
        },
        {
            id: "2",
            position: { x: 350, y: -100 },
            type: "objectNode",
            data: {
                label: "Warehouses",
                columns: [
                    { title: "id", type: "uuid" },
                    { title: "name", type: "varchar" },
                    { title: "address", type: "varchar" },
                    { title: "capacity", type: "int4" },
                ],
            },
        },
        {
            id: "3",
            position: { x: 350, y: 200 },
            type: "objectNode",
            data: {
                label: "Suppliers",
                columns: [
                    { title: "id", type: "uuid" },
                    { title: "name", type: "varchar" },
                    { title: "description", type: "varchar" },
                    { title: "country", type: "varchar" },
                ],
            },
        },
    ];

    const defaultEdges = [
        {
            id: "products-warehouses",
            source: "1",
            target: "2",
            sourceHandle: "warehouse_id",
            targetHandle: "id",
        },
        {
            id: "products-suppliers",
            source: "1",
            target: "3",
            sourceHandle: "supplier_id",
            targetHandle: "id",
        },
    ];

    return (
        <ReactFlow
            defaultNodes={defaultNodes}
            defaultEdges={defaultEdges}
            nodeTypes={nodeTypes}
            fitView
        >
            <Background />
            <Controls />
            <MiniMap />
        </ReactFlow>
    )
};