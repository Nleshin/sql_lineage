import { useSelector } from 'react-redux';
import { Group, Panel } from "react-resizable-panels";
import Separator from '../../resizePanel/Separator/Separator';

import { selectQueryId, selectQueries, setQueryId } from '../../../redux/lineageReducer';
import SqlEditor from './SqlEditor/SqlEditor';
import Diagram from './Diagram/Diagram';

export default function Lineage() {

    const queries = useSelector(selectQueries);
    const queries_ids = Object.keys(queries);
    const queryId = useSelector(selectQueryId);
    
    return (
        <Group>
            <Panel id="left">
                <SqlEditor
                    queries={queries}
                    queries_ids={queries_ids}
                    queryId={queryId}
                />
            </Panel>
            <Separator />
            <Panel id="right">
                <Diagram lineage={queries[queryId].lineage} />
            </Panel>
        </Group >
    )
}
