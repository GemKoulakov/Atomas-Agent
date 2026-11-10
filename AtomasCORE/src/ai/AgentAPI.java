package ai;

import model.State;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.List;

public class AgentAPI implements AI  {
    private final HttpClient client;

    public AgentAPI() {
        this.client= HttpClient.newHttpClient();
    }

    @Override public int getMove(State state) {
        List<Integer> board = state.getBoardElements();
        Integer CenterAtom = state.getCentreElement();
        
        String json= "{\"board\":" + board + ",\"centre\":" + CenterAtom + "}";
        System.out.println(json);

        HttpRequest request= HttpRequest.newBuilder()
            .uri(URI.create("http://localhost:8000/move"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(json))
            .build();

        try {
            HttpResponse<String> response= client.send(request, HttpResponse.BodyHandlers.ofString());
            String body= response.body();
            System.out.println("Python response: " + body);
            int move = Integer.parseInt(body.replaceAll("[^0-9-]", ""));
            return move;
        }catch (Exception e) {
            throw new RuntimeException("Failed to communicate with Python API", e);
        }
    }
}
