#!/usr/bin/env bash
set -e

PROJECT="project-frontend"

echo "Creating Vite + React + TypeScript app: $PROJECT"
npm create vite@latest $PROJECT -- --template react-ts

cd $PROJECT

echo "Installing runtime dependencies..."
npm install @mui/material @mui/icons-material @emotion/react @emotion/styled react-router-dom @types/react-router-dom @tanstack/react-query react-dropzone msw

echo "Installing dev dependencies..."
npm install -D eslint prettier eslint-config-prettier eslint-plugin-react @typescript-eslint/parser @typescript-eslint/eslint-plugin husky lint-staged pretty-quick

# Add useful npm scripts
npm pkg set scripts.lint="eslint 'src/**/*.{ts,tsx}'"
npm pkg set scripts.format="prettier --write ."
npm pkg set scripts.prepare="husky install"

echo "Creating folder structure..."
mkdir -p src/api src/assets src/components/UploadDropzone src/components/FileList src/components/ProgressBar src/components/Chart src/components/ReportCard \
  src/features/Home src/features/UploadJob src/features/Reports src/features/Settings src/hooks src/layout src/routes src/theme src/utils src/mocks public

echo "Adding starter files..."

cat > src/main.tsx <<'EOF'
import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { ThemeProvider } from "@mui/material/styles";
import CssBaseline from "@mui/material/CssBaseline";
import App from "./App";
import theme from "./theme/theme";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <BrowserRouter>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <App />
      </ThemeProvider>
    </BrowserRouter>
  </React.StrictMode>
);
EOF

cat > src/App.tsx <<'EOF'
import React from "react";
import { Routes, Route } from "react-router-dom";
import Home from "./features/Home/Home";
import UploadForm from "./features/UploadJob/UploadForm";
import Topbar from "./components/Topbar";

export default function App() {
  return (
    <>
      <Topbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/upload" element={<UploadForm />} />
      </Routes>
    </>
  );
}
EOF

cat > src/theme/theme.ts <<'EOF'
import { createTheme } from "@mui/material/styles";

const theme = createTheme({
  palette: {
    primary: { main: "#1976d2" }
  }
});

export default theme;
EOF

cat > src/index.css <<'EOF'
body { margin: 0; font-family: Inter, Roboto, "Helvetica Neue", Arial; }
#root { height: 100%; }
EOF

cat > src/components/Topbar.tsx <<'EOF'
import React from "react";
import AppBar from "@mui/material/AppBar";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import { Link as RouterLink } from "react-router-dom";

export default function Topbar() {
  return (
    <AppBar position="static">
      <Toolbar>
        <Typography variant="h6" sx={{ flexGrow: 1 }}>
          AutoDataLab
        </Typography>
        <Button color="inherit" component={RouterLink} to="/upload">Upload</Button>
      </Toolbar>
    </AppBar>
  );
}
EOF

cat > src/features/Home/Home.tsx <<'EOF'
import React from "react";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import { Link as RouterLink } from "react-router-dom";

export default function Home() {
  return (
    <Container sx={{ py: 8 }}>
      <Typography variant="h3" gutterBottom>AutoDataLab</Typography>
      <Typography variant="h6" paragraph>
        Upload a dataset, get automated cleaning, EDA and ML reports.
      </Typography>
      <Button variant="contained" component={RouterLink} to="/upload">Get started</Button>
    </Container>
  );
}
EOF

cat > src/features/UploadJob/UploadForm.tsx <<'EOF'
import React from "react";
import Container from "@mui/material/Container";
import Typography from "@mui/material/Typography";

export default function UploadForm() {
  return (
    <Container sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>Upload dataset</Typography>
      <p>Dropzone and upload UI will go here.</p>
    </Container>
  );
}
EOF

cat > .eslintrc.cjs <<'EOF'
module.exports = {
  root: true,
  parser: "@typescript-eslint/parser",
  plugins: ["@typescript-eslint"],
  extends: ["eslint:recommended", "plugin:react/recommended", "plugin:@typescript-eslint/recommended", "prettier"],
  settings: { react: { version: "detect" } },
  env: { browser: true, node: true, es6: true },
  rules: {}
};
EOF

cat > .prettierrc <<'EOF'
{"printWidth":80,"singleQuote":true,"trailingComma":"es5"}
EOF

cat > .lintstagedrc.json <<'EOF'
{
  "src/**/*.{ts,tsx,js,jsx}": ["eslint --fix", "prettier --write"]
}
EOF

# Initialize husky and pre-commit hook
npm run prepare
npx husky add .husky/pre-commit "npx lint-staged"
chmod +x .husky/pre-commit

echo ""
echo "Scaffold complete!"
echo "Next steps:"
echo "  1) cd $PROJECT"
echo "  2) npm run dev"
echo "  3) Start editing src/ to build UI"