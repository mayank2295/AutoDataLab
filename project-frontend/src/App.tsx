import { Routes, Route } from "react-router-dom";
import Home from "./features/Home/Home";
import UploadForm from "./features/Home/UploadJob/UploadForm";
import UploadStatus from "./features/Home/UploadJob/Uploadstatus";
import ResultView from "./features/Home/UploadJob/ResultView";
import Topbar from "./components/Topbar";

export default function App() {
  return (
    <>
      <Topbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/upload" element={<UploadForm />} />
        <Route path="/jobs/:id" element={<UploadStatus />} />
        <Route path="/results/:id" element={<ResultView />} />
      </Routes>
    </>
  );
}
