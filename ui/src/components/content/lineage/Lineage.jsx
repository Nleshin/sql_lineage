import Diagram from './Diagram/Diagram';
import { Group, Panel } from "react-resizable-panels";

import SqlEditor from './SqlEditor/SqlEditor';
import Separator from '../../resizePanel/Separator/Separator';

export default function Lineage() {
    return (
        <Group>
            <Panel id="left" minSize={"14em"}>
                <SqlEditor />
            </Panel>
            <Separator />
            <Panel id="right">
                <Diagram />
            </Panel>
        </Group >
    )
}
