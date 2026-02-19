import Header from "../components/layout/Header";
import Card, { CardBody } from "../components/ui/Card";

export default function Settings() {
  return (
    <div>
      <Header
        title="Settings"
        description="Configure your workspace preferences"
      />

      <div className="space-y-6 max-w-2xl">
        <Card>
          <CardBody>
            <h3 className="text-sm font-semibold text-navy-800 mb-4">
              Notification Preferences
            </h3>
            <div className="space-y-3">
              <label className="flex items-center justify-between p-3 bg-navy-50 rounded-lg cursor-pointer">
                <div>
                  <p className="text-sm font-medium text-navy-800">
                    Regulatory Updates
                  </p>
                  <p className="text-xs text-navy-500">
                    Get notified when EASA regulations change
                  </p>
                </div>
                <input
                  type="checkbox"
                  className="h-4 w-4 text-navy-700 rounded"
                  defaultChecked
                />
              </label>
              <label className="flex items-center justify-between p-3 bg-navy-50 rounded-lg cursor-pointer">
                <div>
                  <p className="text-sm font-medium text-navy-800">
                    Analysis Complete
                  </p>
                  <p className="text-xs text-navy-500">
                    Get notified when a compliance analysis finishes
                  </p>
                </div>
                <input
                  type="checkbox"
                  className="h-4 w-4 text-navy-700 rounded"
                  defaultChecked
                />
              </label>
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardBody>
            <h3 className="text-sm font-semibold text-navy-800 mb-4">
              API Keys
            </h3>
            <div className="space-y-3">
              <div>
                <label className="block text-sm text-navy-600 mb-1">
                  OpenAI API Key
                </label>
                <input
                  type="password"
                  placeholder="sk-..."
                  className="w-full rounded-lg border border-navy-200 px-3 py-2 text-sm text-navy-800 focus:outline-none focus:ring-2 focus:ring-navy-500"
                  disabled
                />
                <p className="text-xs text-navy-400 mt-1">
                  Configured via environment variable
                </p>
              </div>
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
