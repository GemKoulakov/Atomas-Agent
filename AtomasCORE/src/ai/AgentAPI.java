package ai;

import model.State;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.List;

public class AgentAPI implements AI  {
    private final HttpClient client;
    private final String agent;

    public AgentAPI(String agentName) {
        this.agent= agentName;
        this.client= HttpClient.newHttpClient();
    }

    @Override 
    public int getMove(State state) {
        try {
            Thread.sleep(1000);
        } catch (InterruptedException e) {
            e.printStackTrace();
        }

        List<Integer> board = state.getBoardElements();
        Integer CenterAtom = state.getCentreElement();
        Integer moves = state.getNumberOfMoves();
        
        String json = "{\"agent\":\"" + agent +
                    "\",\"board\":" + board +
                    ",\"center\":" + CenterAtom +
                    ",\"moves\":" + moves + "}";
        //System.out.println(json);

        HttpRequest request= HttpRequest.newBuilder()
            .uri(URI.create("http://localhost:8000/move"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(json))
            .build();

        try {
            HttpResponse<String> response= client.send(request, HttpResponse.BodyHandlers.ofString());
            String body= response.body();
            //System.out.println("Python response: " + body);
            int move = Integer.parseInt(body.replaceAll("[^0-9-]", ""));
            System.out.println(move);
            return move;
        }catch (Exception e) {
            throw new RuntimeException("Failed to communicate with Python API", e);
        }
    }
}
