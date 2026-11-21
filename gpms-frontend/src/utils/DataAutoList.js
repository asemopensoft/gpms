import sharedDataList from "../shared-project-v4/src/utils/dataList";
import DataAutoListGPMS from "./DataAutoListGPMS";
import DataAutoListPortal from "./DataAutoListPortal";

export default function dataList(param) {
  return {
    ...sharedDataList(param),
    ...(DataAutoListPortal ? DataAutoListPortal(param) : {}),
    ...DataAutoListGPMS(param),
  };
}

